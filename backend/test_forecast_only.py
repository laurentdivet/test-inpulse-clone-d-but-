#!/usr/bin/env python
"""Test final rapide"""
import sys
import os

# Setup path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest

if __name__ == "__main__":
    # Tester seulement test_forecast.py
    exit_code = pytest.main([
        "tests/test_forecast.py",
        "-v",
        "--tb=short"
    ])
    
    print(f"\n{'='*80}")
    print(f"Exit code: {exit_code}")
    print(f"{'='*80}")
    
    sys.exit(exit_code)
