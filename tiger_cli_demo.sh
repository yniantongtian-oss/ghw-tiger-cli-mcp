#!/usr/bin/env bash
# Tiger CLI walkthrough. Install: curl -fsSL https://cli.tigerdata.com | sh
# Auth: `tiger auth login` (OAuth, or --headless for a device code) or TIGER_PUBLIC_KEY/TIGER_SECRET_KEY client credentials.
set -uo pipefail
export TIGER_ANALYTICS=false TIGER_VERSION_CHECK=false TIGER_COLOR=false
run() { echo; echo "\$ $*"; "$@" 2>&1; }
run tiger version
run tiger mcp list
if tiger auth status >/dev/null 2>&1; then
  run tiger auth status
  run tiger service list
  run tiger service get "${TIGER_SERVICE_ID}"
  run tiger db ping "${TIGER_SERVICE_ID}"
  run tiger db extensions list "${TIGER_SERVICE_ID}"
  run tiger db query "${TIGER_SERVICE_ID}" -c "SELECT hypertable_name, num_chunks FROM timescaledb_information.hypertables ORDER BY 1"
  run tiger db query "${TIGER_SERVICE_ID}" -c "SELECT host, round(avg(cpu_pct)::numeric,1) AS avg_cpu FROM ghw24.server_metrics WHERE time > now() - interval '1 hour' GROUP BY 1 ORDER BY 2 DESC"
else
  echo; echo "(not authenticated: run 'tiger auth login' to enable service_* and db_* commands)"
fi
