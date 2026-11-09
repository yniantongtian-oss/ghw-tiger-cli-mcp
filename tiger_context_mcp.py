"""tiger-context-mcp: a small Model Context Protocol server that gives AI agents
safe, live context from a Tiger Cloud (TimescaleDB) service.

Transport: stdio (works with Cursor, Claude Desktop/Code, VS Code, Codex ...).
Connection: DATABASE_URL environment variable. Every query runs inside a
READ ONLY transaction with a statement timeout and a row cap, so an agent can
inspect and reason over the data but never modify it.
"""
import json, os
from contextlib import contextmanager
from typing import Any
import psycopg
import psycopg.sql
from mcp.server.fastmcp import FastMCP

MAX_ROWS = int(os.environ.get("MCP_MAX_ROWS", "200"))
TIMEOUT_MS = int(os.environ.get("MCP_STATEMENT_TIMEOUT_MS", "15000"))
mcp = FastMCP("tiger-context")


@contextmanager
def ro_cursor():
    with psycopg.connect(os.environ["DATABASE_URL"], application_name="tiger-context-mcp") as conn:
        conn.read_only = True
        with conn.cursor() as cur:
            cur.execute(f"SET LOCAL statement_timeout = {TIMEOUT_MS}")
            yield cur


def rows(cur, sql: str, params: Any = None, limit: int = MAX_ROWS) -> dict:
    cur.execute(sql, params)
    cols = [d.name for d in cur.description]
    data = cur.fetchmany(limit + 1)
    return {"columns": cols, "rows": [[str(v) if v is not None else None for v in r] for r in data[:limit]],
            "truncated": len(data) > limit}


@mcp.tool()
def service_info() -> dict:
    """PostgreSQL / TimescaleDB versions, installed extensions and database size of the connected Tiger Cloud service."""
    with ro_cursor() as cur:
        cur.execute("SELECT version(), current_database(), pg_size_pretty(pg_database_size(current_database()))")
        v, db, size = cur.fetchone()
        ext = rows(cur, "SELECT extname, extversion FROM pg_extension ORDER BY 1")
        return {"version": v, "database": db, "size": size, "extensions": ext["rows"]}


@mcp.tool()
def list_hypertables() -> dict:
    """List TimescaleDB hypertables with chunk counts, columnstore status and on-disk size."""
    with ro_cursor() as cur:
        return rows(cur, """
            SELECT h.hypertable_schema || '.' || h.hypertable_name AS hypertable, h.num_dimensions, h.num_chunks,
                   h.compression_enabled AS columnstore,
                   pg_size_pretty(hypertable_size(format('%I.%I', h.hypertable_schema, h.hypertable_name)::regclass)) AS size
            FROM timescaledb_information.hypertables h ORDER BY 1""")


@mcp.tool()
def describe_table(table: str) -> dict:
    """Columns, types, approximate row count and (for hypertables) partitioning dimensions of `schema.table`."""
    schema, _, name = table.rpartition(".")
    schema = schema or "public"
    with ro_cursor() as cur:
        cols = rows(cur, """SELECT column_name, data_type, is_nullable FROM information_schema.columns
                            WHERE table_schema=%s AND table_name=%s ORDER BY ordinal_position""", (schema, name))
        if not cols["rows"]:
            return {"error": f"table {schema}.{name} not found"}
        cur.execute("SELECT reltuples::bigint FROM pg_class WHERE oid = to_regclass(%s)", (f"{schema}.{name}",))
        est = cur.fetchone()[0]
        dims = rows(cur, """SELECT column_name, dimension_type, time_interval::text, num_partitions
                            FROM timescaledb_information.dimensions WHERE hypertable_schema=%s AND hypertable_name=%s
                            ORDER BY dimension_number""", (schema, name))
        return {"table": f"{schema}.{name}", "columns": cols["rows"], "approx_rows": est, "dimensions": dims["rows"]}


@mcp.tool()
def time_bucket_summary(table: str, time_column: str, value_column: str, bucket: str = "1 day",
                        since: str = "30 days", group_by: str | None = None) -> dict:
    """Aggregate a numeric column with TimescaleDB time_bucket: avg/min/max/count per bucket over the most recent `since` interval
    (relative to the newest row). Optional `group_by` column."""
    with ro_cursor() as cur:
        t = psycopg.sql.Identifier(*table.split("."))
        tc, vc = psycopg.sql.Identifier(time_column), psycopg.sql.Identifier(value_column)
        g = psycopg.sql.SQL(", {}").format(psycopg.sql.Identifier(group_by)) if group_by else psycopg.sql.SQL("")
        q = psycopg.sql.SQL("""
            SELECT time_bucket(%s::interval, {tc}) AS bucket{g}, round(avg({vc})::numeric, 2) AS avg,
                   min({vc}) AS min, max({vc}) AS max, count(*) AS n
            FROM {t} WHERE {tc} > (SELECT max({tc}) FROM {t}) - %s::interval
            GROUP BY 1{g} ORDER BY 1{g}""").format(t=t, tc=tc, vc=vc, g=g)
        return rows(cur, q, (bucket, since))


@mcp.tool()
def query(sql: str) -> dict:
    """Run an arbitrary read-only SQL query (SELECT / EXPLAIN / SHOW). Writes are rejected by the READ ONLY transaction."""
    with ro_cursor() as cur:
        return rows(cur, sql)


@mcp.resource("tiger://schema")
def schema_resource() -> str:
    """Compact text schema of all user tables, for an agent's context window."""
    with ro_cursor() as cur:
        r = rows(cur, """SELECT table_schema||'.'||table_name, string_agg(column_name||' '||data_type, ', ' ORDER BY ordinal_position)
                         FROM information_schema.columns WHERE table_schema NOT IN ('pg_catalog','information_schema')
                           AND table_schema NOT LIKE '\\_timescaledb%%' AND table_schema NOT LIKE 'timescaledb%%' AND table_schema <> 'toolkit_experimental'
                         GROUP BY 1 ORDER BY 1""", limit=500)
        return "\n".join(f"{t}({c})" for t, c in r["rows"])


if __name__ == "__main__":
    mcp.run()
