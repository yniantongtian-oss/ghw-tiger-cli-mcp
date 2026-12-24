# ghw-tiger-cli-mcp — live Tiger Cloud context for AI agents (MCP + Tiger CLI)

MLH Global Hack Week: Builders Week · Tiger Data Challenge 3 *"Supercharge AI Agents with Tiger CLI or MCP Server"*.

Two ways to plug a Tiger Cloud database into an AI agent:

### 1. `tiger-context` — a custom MCP server (`tiger_context_mcp.py`)
A small Model Context Protocol server (Python, stdio) that connects straight to a Tiger Cloud service via `DATABASE_URL` and exposes:

| tool / resource | what the agent gets |
|---|---|
| `service_info` | PostgreSQL + TimescaleDB versions, extensions, DB size |
| `list_hypertables` | hypertables with chunk counts, columnstore status, size |
| `describe_table(table)` | columns, row estimate, partitioning dimensions |
| `time_bucket_summary(...)` | avg/min/max/count per `time_bucket`, optional group-by — time-series context without writing SQL |
| `query(sql)` | any read-only SQL |
| `tiger://schema` (resource) | compact schema text for the context window |

**Safety:** every call runs in a `READ ONLY` transaction with a statement timeout and a row cap, so agents can inspect and reason over live
data but can't change it (the demo proves a `DELETE` is rejected).

`agent_session.py` drives the server exactly like an agent host (spawn over stdio → `tools/list` → `tools/call`), investigates a seeded
CPU incident in the `ghw24.server_metrics` hypertable and writes the transcript, including the agent's finding, to
[`results/mcp_session.md`](results/mcp_session.md).

### 2. Tiger CLI + its built-in MCP server
`tiger_cli_demo.sh` installs/uses the official [Tiger CLI](https://github.com/timescale/tiger-cli): `tiger mcp list` shows the official
MCP tools (`service_*`, `db_query`, `db_schema`, docs search, skills); after `tiger auth login` it runs `tiger service get`, `tiger db ping`,
`tiger db extensions list` and `tiger db query` against the service. Output: [`results/tiger_cli.txt`](results/tiger_cli.txt).

## Use it from Cursor / Claude Code / VS Code
`.cursor/mcp.json` registers both servers:

```json
{ "mcpServers": {
    "tiger":         { "command": "tiger",  "args": ["mcp", "start"] },
    "tiger-context": { "command": "python", "args": ["tiger_context_mcp.py"], "env": { "DATABASE_URL": "${env:DATABASE_URL}" } } } }
```
For Claude Code: `claude mcp add tiger-context -e DATABASE_URL=$DATABASE_URL -- python tiger_context_mcp.py` (or `tiger mcp install claude-code`).

## Run it
```bash
cp .env.example .env && export $(grep -v '^#' .env | xargs)
pip install -r requirements.txt
python seed.py            # 24h of per-minute metrics for 4 hosts, with an incident on api-3
python agent_session.py   # MCP client session -> results/mcp_session.md
curl -fsSL https://cli.tigerdata.com | sh && tiger auth login && ./tiger_cli_demo.sh
```
`.github/workflows/run-live.yml` does all of this in GitHub Actions against the live service (secrets: `DATABASE_URL`, optional `TIGER_PUBLIC_KEY`,
`TIGER_SECRET_KEY`, `TIGER_SERVICE_ID`). Use **Actions → run-against-tiger-cloud → Run workflow** to launch the existing manual workflow.

## Stack
Tiger Cloud (TimescaleDB) · Model Context Protocol (Python SDK, FastMCP, stdio) · Tiger CLI + Tiger MCP · psycopg 3

## Offline reports

Compare archived results with Python 3.10+ and the standard library. Clone this repo and any of the three companion projects as siblings under one directory. Run these commands from that directory.

```sh
python ghw-tiger-cli-mcp/report_overview.py
python ghw-tiger-cli-mcp/report_overview.py --root . --require-all
```

The JSON output lists source paths, metrics and a status for each report. A missing checkout or unreadable report leaves the others available. The second command returns exit code 1 for an incomplete set. The reader opens saved files only. It never starts a server, downloads models, applies a schema or queries the cloud.

| Checkout | Saved measurement |
| --- | --- |
| [Hypertable](https://github.com/yniantongtian-oss/ghw-tiger-hypertable) | Number of hourly weather observations |
| This project | MCP protocol, number of calls and distinct tools called |
| [Streaming](https://github.com/yniantongtian-oss/ghw-tiger-streaming) | Event and wiki counts in the saved snapshot |
| [Vector search](https://github.com/yniantongtian-oss/ghw-tiger-pgvector) | Number of stories and monthly chunks |

The snapshots can come from different runs. Tool call counts include failed attempts, including the read-only demonstration. Run `python -m unittest` inside each project for offline checks.
