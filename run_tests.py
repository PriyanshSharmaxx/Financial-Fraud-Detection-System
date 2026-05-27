#!/usr/bin/env python3
"""
Run tests for the fraud detection system
"""

import subprocess
import sys


def run_tests():
    """Run all tests and generate coverage report."""
    print("=" * 80)
    print("Running Fraud Detection System Tests")
    print("=" * 80)
    
    # Run pytest with coverage
    cmd = [
        "python", "-m", "pytest",
        "tests/",
        "-v",
        "--cov=src",
        "--cov=api",
        "--cov-report=html",
        "--cov-report=term-missing"
    ]
    
    result = subprocess.run(cmd)
    
    if result.returncode == 0:
        print("\n" + "=" * 80)
        print("✅ All tests passed!")
        print("=" * 80)
    else:
        print("\n" + "=" * 80)
        print("❌ Some tests failed!")
        print("=" * 80)
    
    return result.returncode


if __name__ == "__main__":
    sys.exit(run_tests())
