# MCP session against Tiger Cloud

Server: `tiger-context` (protocol 2025-11-25) - 2026-11-09 07:59:02 UTC

## tools/list

- **service_info**: PostgreSQL / TimescaleDB versions, installed extensions and database size of the connected Tiger Cloud service.
- **list_hypertables**: List TimescaleDB hypertables with chunk counts, columnstore status and on-disk size.
- **describe_table**: Columns, types, approximate row count and (for hypertables) partitioning dimensions of `schema.table`.
- **time_bucket_summary**: Aggregate a numeric column with TimescaleDB time_bucket: avg/min/max/count per bucket over the most recent `since` interval
- **query**: Run an arbitrary read-only SQL query (SELECT / EXPLAIN / SHOW). Writes are rejected by the READ ONLY transaction.

## tools/call `service_info` 

```json
{
  "version": "PostgreSQL 18.6 (Ubuntu 18.6-1.pgdg22.04+2) on aarch64-unknown-linux-gnu, compiled by gcc (Ubuntu 11.4.0-1ubuntu1~22.04.3) 11.4.0, 64-bit",
  "database": "tsdb",
  "size": "54 MB",
  "extensions": [
    [
      "pg_buffercache",
      "1.6"
    ],
    [
      "pg_stat_statements",
      "1.12"
    ],
    [
      "plpgsql",
      "1.0"
    ],
    [
      "postgres_fdw",
      "1.2"
    ],
    [
      "timescaledb",
      "2.31.0"
    ],
    [
      "timescaledb_toolkit",
      "1.26.0"
    ]
  ]
}
```

## tools/call `list_hypertables` 

```json
{
  "columns": [
    "hypertable",
    "num_dimensions",
    "num_chunks",
    "columnstore",
    "size"
  ],
  "rows": [
    [
      "ghw23.weather",
      "1",
      "105",
      "True",
      "15 MB"
    ],
    [
      "ghw23.weather_ts",
      "2",
      "100",
      "False",
      "22 MB"
    ],
    [
      "ghw24.server_metrics",
      "1",
      "5",
      "False",
      "800 kB"
    ]
  ],
  "truncated": false
}
```

## tools/call `describe_table` {"table": "ghw24.server_metrics"}

```json
{
  "table": "ghw24.server_metrics",
  "columns": [
    [
      "time",
      "timestamp with time zone",
      "NO"
    ],
    [
      "host",
      "text",
      "NO"
    ],
    [
      "cpu_pct",
      "double precision",
      "YES"
    ],
    [
      "mem_pct",
      "double precision",
      "YES"
    ],
    [
      "req_per_s",
      "double precision",
      "YES"
    ]
  ],
  "approx_rows": -1,
  "dimensions": [
    [
      "time",
      "Time",
      "06:00:00",
      null
    ]
  ]
}
```

## tools/call `time_bucket_summary` {"table": "ghw24.server_metrics", "time_column": "time", "value_column": "cpu_pct", "bucket": "1 hour", "since": "6 hours", "group_by": "host"}

```json
{
  "columns": [
    "bucket",
    "host",
    "avg",
    "min",
    "max",
    "n"
  ],
  "rows": [
    [
      "2026-11-09 02:00:00+00:00",
      "api-1",
      "17.57",
      "10.992666288516777",
      "26.260201505803142",
      "60"
    ],
    [
      "2026-11-09 02:00:00+00:00",
      "api-2",
      "17.39",
      "10.729662284877955",
      "23.890505326368675",
      "60"
    ],
    [
      "2026-11-09 02:00:00+00:00",
      "api-3",
      "16.67",
      "10.24746617154398",
      "25.572185529256764",
      "60"
    ],
    [
      "2026-11-09 02:00:00+00:00",
      "worker-1",
      "17.39",
      "10.271469099913412",
      "26.493453850678062",
      "60"
    ],
    [
      "2026-11-09 03:00:00+00:00",
      "api-1",
      "17.84",
      "10.92545523238719",
      "25.57870602795203",
      "60"
    ],
    [
      "2026-11-09 03:00:00+00:00",
      "api-2",
      "17.42",
      "10.53140916898151",
      "25.207528789111453",
      "60"
    ],
    [
      "2026-11-09 03:00:00+00:00",
      "api-3",
      "17.51",
      "11.036976397007441",
      "24.881257569813098",
      "60"
    ],
    [
      "2026-11-09 03:00:00+00:00",
      "worker-1",
      "16.83",
      "11.094851202366563",
      "23.79640149518408",
      "60"
    ],
    [
      "2026-11-09 04:00:00+00:00",
      "api-1",
      "29.55",
      "18.972420462885495",
      "41.17060664092838",
      "60"
    ],
    [
      "2026-11-09 04:00:00+00:00",
      "api-2",
      "28.90",
      "17.958082871528344",
      "38.679169978882996",
      "60"
    ],
    [
      "2026-11-09 04:00:00+00:00",
      "api-3",
      "29.76",
      "18.968959046484855",
      "40.3918304425239",
      "60"
    ],
    [
      "2026-11-09 04:00:00+00:00",
      "worker-1",
      "29.19",
      "18.84743059085327",
      "39.9894855155168",
      "60"
    ],
    [
      "2026-11-09 05:00:00+00:00",
      "api-1",
      "41.71",
      "32.51596826049307",
      "49.34492454502224",
      "60"
    ],
    [
      "2026-11-09 05:00:00+00:00",
      "api-2",
      "42.20",
      "32.971440376611234",
      "49.07184995776818",
      "60"
    ],
    [
      "2026-11-09 05:00:00+00:00",
      "api-3",
      "41.54",
      "33.67719299556311",
      "49.82329163848688",
      "60"
    ],
    [
      "2026-11-09 05:00:00+00:00",
      "worker-1",
      "41.46",
      "33.798973338475626",
      "49.73989397967353",
      "60"
    ],
    [
      "2026-11-09 06:00:00+00:00",
      "api-1",
      "43.56",
      "36.47499216769433",
      "49.554345562801544",
      "60"
    ],
    [
      "2026-11-09 06:00:00+00:00",
      "api-2",
      "43.72",
      "37.013500236016625",
      "49.88401752188532",
      "60"
    ],
    [
      "2026-11-09 06:00:00+00:00",
      "api-3",
      "43.12",
      "35.22117139699523",
      "49.819652090967736",
      "60"
    ],
    [
      "2026-11-09 06:00:00+00:00",
      "worker-1",
      "43.22",
      "35.77866913475763",
      "49.99962673903504",
      "60"
    ],
    [
      "2026-11-09 07:00:00+00:00",
      "api-1",
      "32.89",
      "22.63864520205418",
      "43.04682502703913",
      "60"
    ],
    [
      "2026-11-09 07:00:00+00:00",
      "api-2",
      "32.25",
      "21.633287809758198",
      "43.08271733586382",
      "60"
    ],
    [
      "2026-11-09 07:00:00+00:00",
      "api-3",
      "69.92",
      "33.103486559852854",
      "93.68313186928225",
      "60"
    ],
    [
      "2026-11-09 07:00:00+00:00",
      "worker-1",
      "32.77",
 
...
```

## tools/call `query` {"sql": "SELECT host, round(avg(cpu_pct)::numeric,1) AS avg_cpu, round(max(cpu_pct)::numeric,1) AS peak_cpu, round(avg(mem_pct)::numeric,1) AS avg_mem FROM ghw24.server_metrics WHERE time > now() - interval '1 hour' GROUP BY host ORDER BY avg_cpu DESC"}

```json
{
  "columns": [
    "host",
    "avg_cpu",
    "peak_cpu",
    "avg_mem"
  ],
  "rows": [
    [
      "api-3",
      "69.9",
      "93.7",
      "60.4"
    ],
    [
      "api-1",
      "32.9",
      "43.0",
      "58.3"
    ],
    [
      "worker-1",
      "32.8",
      "43.5",
      "60.2"
    ],
    [
      "api-2",
      "32.3",
      "43.1",
      "60.3"
    ]
  ],
  "truncated": false
}
```

> **Agent finding:** `api-3` averaged 69.9% CPU over the last hour (peak 93.7%), 2.1x the rest of the fleet (32.7%). Memory is flat, so this looks like a CPU-bound incident on api-3 rather than a fleet-wide load spike.

## tools/call `query` {"sql": "DELETE FROM ghw24.server_metrics"}

_(tool returned an error - expected for the write attempt)_
```json
Error executing tool query: cannot execute DELETE in a read-only transaction
```

## resources/read `tiger://schema` (first lines)

```
ghw23.weather(time timestamp with time zone, city text, temperature_c double precision, humidity_pct double precision, wind_kmh double precision, precipitation_mm double precision)
ghw23.weather_ts(time timestamp with time zone, city text, temperature_c double precision, humidity_pct double precision, wind_kmh double precision, precipitation_mm double precision)
ghw24.server_metrics(time timestamp with time zone, host text, cpu_pct double precision, mem_pct double precision, req_per_s double precision)
public.pg_buffercache(bufferid integer, relfilenode oid, reltablespace oid, reldatabase oid, relforknumber smallint, relblocknumber bigint, isdirty boolean, usagecount smallint, pinning_backends integer)
public.pg_buffercache_numa(bufferid integer, os_page_num bigint, numa_node integer)
public.pg_stat_statements(userid oid, dbid oid, toplevel boolean, queryid bigint, query text, plans bigint, total_plan_time double precision, min_plan_time double precision, max_plan_time double precision, mean_plan_time double precision, stddev_plan_time double precision, calls bigint, total_exec_time double precision, min_exec_time double precision, max_exec_time double precision, mean_exec_time double precision, stddev_exec_time double precision, rows bigint, shared_blks_hit bigint, shared_blks_read bigint, shared_blks_dirtied bigint, shared_blks_written bigint, local_blks_hit bigint, local_blks_read bigint, local_blks_dirtied bigint, local_blks_written bigint, temp_blks_read bigint, temp_blks_written bigint, shared_blk_read_time double precision, shared_blk_write_time double precision, local_blk_read_time double precision, local_blk_write_time double precision, temp_blk_read_time double precision, temp_blk_write_time double precision, wal_records bigint, wal_fpi bigint, wal_bytes numeric, wal_buffers_full bigint, jit_functions bigint, jit_generation_time double precision, jit_inlining_count bigint, jit_inlining_time double precision, jit_optimization_count bigint, jit_optimization_time double precision, jit_emission_count bigint, jit_emission_time double precision, jit_deform_count bigint, jit_deform_time double precision, parallel_workers_to_launch bigint, parallel_workers_launched bigint, stats_since timestamp with time zone, minmax_stats_since timestamp with time zone)
public.pg_stat_statements_info(dealloc bigint, stats_reset timestamp with time zone)
```
