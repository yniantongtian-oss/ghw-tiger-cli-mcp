"""Seeds a small live-context dataset for the agent: 24h of per-minute server
metrics for 4 hosts in a hypertable (ghw24.server_metrics), with a CPU incident
on one host in the last hour so the agent has something to find."""
import os, psycopg
SQL = """
CREATE SCHEMA IF NOT EXISTS ghw24;
DROP TABLE IF EXISTS ghw24.server_metrics;
CREATE TABLE ghw24.server_metrics (time timestamptz NOT NULL, host text NOT NULL,
  cpu_pct double precision, mem_pct double precision, req_per_s double precision);
SELECT create_hypertable('ghw24.server_metrics', by_range('time', INTERVAL '6 hours'));
INSERT INTO ghw24.server_metrics
SELECT t, h,
  least(100, 25 + 15*sin(extract(epoch FROM t)/3600.0) + random()*10
        + CASE WHEN h='api-3' AND t > now() - interval '40 minutes' THEN 55 ELSE 0 END),
  50 + random()*20, 200 + 80*sin(extract(epoch FROM t)/7200.0) + random()*40
FROM generate_series(now() - interval '24 hours', now(), interval '1 minute') t,
     unnest(ARRAY['api-1','api-2','api-3','worker-1']) h;
"""
with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as c:
    c.execute(SQL)
    print("seeded rows:", c.execute("SELECT count(*) FROM ghw24.server_metrics").fetchone()[0])
