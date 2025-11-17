#!/bin/bash
set -e

echo "========================================"
echo "🧪 Test des 12 corrections"
echo "========================================"

cd "$(dirname "$0")/backend"

python3 -m pytest \
  tests/test_sales_forecast.py::test_sales_forecasts_integrity \
  tests/test_api_customer_orders.py \
  tests/test_internal_customer_orders_auth_mocked.py \
  tests/test_internal_customer_orders_auth_real.py::test_views_exist \
  tests/test_pipeline_end_to_end.py \
  tests/test_pipeline_nightly_cron.py \
  tests/test_pipeline_run.py \
  tests/test_pipeline_runs.py \
  -xvs --tb=short

echo "✅ Tests terminés"
