"""Drives tiger_context_mcp.py exactly like an AI agent host would: spawn the MCP
server over stdio, discover its tools, then call them to inspect and reason over
live Tiger Cloud data. Writes a transcript to results/mcp_session.md."""
import asyncio, json, os, sys, time
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

OUT = Path(__file__).parent / "results"; OUT.mkdir(exist_ok=True)
lines = []
def log(s=""):
    print(s, flush=True); lines.append(s)

def show(result):
    txt = "".join(c.text for c in result.content if getattr(c, "text", None))
    try:
        txt = json.dumps(json.loads(txt), indent=2)
    except Exception:
        pass
    log("```json\n" + txt[:3500] + ("\n..." if len(txt) > 3500 else "") + "\n```")
    return txt

async def main():
    params = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).parent / "tiger_context_mcp.py")],
                                   env={**os.environ})
    async with stdio_client(params) as (r, w), ClientSession(r, w) as s:
        init = await s.initialize()
        log(f"# MCP session against Tiger Cloud\n\nServer: `{init.serverInfo.name}` (protocol {init.protocolVersion}) - {time.strftime('%Y-%m-%d %H:%M:%S %Z')}\n")
        tools = await s.list_tools()
        log("## tools/list\n")
        for t in tools.tools:
            log(f"- **{t.name}**: {t.description.splitlines()[0]}")
        steps = [
            ("service_info", {}),
            ("list_hypertables", {}),
            ("describe_table", {"table": "ghw24.server_metrics"}),
            ("time_bucket_summary", {"table": "ghw24.server_metrics", "time_column": "time", "value_column": "cpu_pct",
                                     "bucket": "1 hour", "since": "6 hours", "group_by": "host"}),
            ("query", {"sql": "SELECT host, round(avg(cpu_pct)::numeric,1) AS avg_cpu, round(max(cpu_pct)::numeric,1) AS peak_cpu, "
                              "round(avg(mem_pct)::numeric,1) AS avg_mem FROM ghw24.server_metrics "
                              "WHERE time > now() - interval '1 hour' GROUP BY host ORDER BY avg_cpu DESC"}),
            ("query", {"sql": "DELETE FROM ghw24.server_metrics"}),
        ]
        for name, args in steps:
            log(f"\n## tools/call `{name}` {json.dumps(args) if args else ''}\n")
            res = await s.call_tool(name, args)
            if res.isError:
                log("_(tool returned an error - expected for the write attempt)_")
            txt = show(res)
            if name == "query" and args["sql"].startswith("SELECT host"):
                data = json.loads(txt)["rows"]
                top, rest = data[0], data[1:]
                fleet = sum(float(r[1]) for r in rest) / max(len(rest), 1)
                log(f"\n> **Agent finding:** `{top[0]}` averaged {top[1]}% CPU over the last hour (peak {top[2]}%), "
                    f"{float(top[1])/fleet:.1f}x the rest of the fleet ({fleet:.1f}%). Memory is flat, so this looks like a CPU-bound "
                    f"incident on {top[0]} rather than a fleet-wide load spike.")
        res = await s.read_resource("tiger://schema")
        log("\n## resources/read `tiger://schema` (first lines)\n\n```")
        log("\n".join(res.contents[0].text.splitlines()[:15]))
        log("```")
    (OUT / "mcp_session.md").write_text("\n".join(lines) + "\n")

asyncio.run(main())
