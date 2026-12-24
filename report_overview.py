"""Summarize saved Tiger challenge reports in sibling checkouts, offline."""

import argparse
import json
from pathlib import Path
import re


def capture(pattern, text):
    match = re.search(pattern, text, re.MULTILINE)
    if match is None:
        raise ValueError("unrecognized report format")
    return match.groups()


def weather(text):
    data = json.loads(text)
    if not isinstance(data, dict) or type(data.get("rows")) is not int or data["rows"] < 0:
        raise ValueError("expected a non-negative row count")
    return {"hourly_observations": data["rows"]}


def session(text):
    protocol, = capture(r"^Server: .*?\(protocol ([\d-]+)\)", text)
    tools = re.findall(r"^## tools/call `([a-zA-Z0-9_]+)`", text, re.MULTILINE)
    if not tools:
        raise ValueError("missing tool calls")
    return {"protocol": protocol, "calls": len(tools), "distinct_tools": len(set(tools))}


def streaming(text):
    rows, wikis = capture(
        r"^### Ingested events\s+\| rows [^\n]*\n\|[-|]+\n"
        r"\| (\d+) \| [^|]+ \| [^|]+ \| [^|]+ \| (\d+) \|",
        text,
    )
    return {"events": int(rows), "wikis": int(wikis)}


def vector(text):
    count, chunks = capture(r"^Loaded \*\*([\d,]+)\*\* stories .*?\((\d+) monthly chunks\)", text)
    return {"stories": int(count.replace(",", "")), "monthly_chunks": int(chunks)}


REPORTS = {
    "ghw-tiger-hypertable": ("results.json", weather),
    "ghw-tiger-cli-mcp": ("mcp_session.md", session),
    "ghw-tiger-streaming": ("RESULTS.md", streaming),
    "ghw-tiger-pgvector": ("RESULTS.md", vector),
}


def overview(parent):
    results = {}
    for repo, (filename, read) in REPORTS.items():
        path = Path(repo) / "results" / filename
        result = {"source": path.as_posix()}
        try:
            text = (parent / path).read_text(encoding="utf-8")
            result.update(read(text), status="ok")
        except FileNotFoundError:
            result["status"] = "missing"
        except (OSError, ValueError):
            result["status"] = "unreadable"
        results[repo] = result
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1],
                        help="parent directory containing the four checkouts")
    parser.add_argument("--require-all", action="store_true",
                        help="return 1 if a saved report is missing or unreadable")
    args = parser.parse_args(argv)
    reports = overview(args.root)
    print(json.dumps(reports, indent=2, sort_keys=True))
    return int(args.require_all and any(item["status"] != "ok" for item in reports.values()))


if __name__ == "__main__":
    raise SystemExit(main())
