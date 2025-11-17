#!/usr/bin/env python3
"""Script pour exécuter les tests qui échouaient."""
import subprocess
import sys

tests = [
    "backend/tests/test_api_customer_orders.py",
    "backend/tests/test_internal_customer_orders_auth_mocked.py",
    "backend/tests/test_internal_customer_orders_auth_real.py",
    "backend/tests/test_pipeline_end_to_end.py",
    "backend/tests/test_pipeline_nightly_cron.py",
    "backend/tests/test_pipeline_run.py",
    "backend/tests/test_pipeline_runs.py",
    "backend/tests/test_sales_forecast.py",
]

cmd = ["python", "-m", "pytest"] + tests + ["-v", "--tb=short"]
result = subprocess.run(cmd, cwd="backend", capture_output=False, text=True)
sys.exit(result.returncode)
