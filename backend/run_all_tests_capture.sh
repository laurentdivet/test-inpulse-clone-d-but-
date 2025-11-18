#!/bin/bash
cd "$(dirname "$0")"
python -m pytest tests/ -v --tb=short > /tmp/all_tests_results.txt 2>&1
echo "Exit code: $?" >> /tmp/all_tests_results.txt
tail -100 /tmp/all_tests_results.txt
