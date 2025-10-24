#!/usr/bin/env python3
"""
Docker Test Runner
Runs adversarial tests inside Docker container
"""

import os
import sys
import json
import time
import logging
from datetime import datetime

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from test_harness import TestHarness
from adversarial_tests import AdversarialTests

def main():
    """Main function to run adversarial tests in Docker"""
    logging.basicConfig(level=logging.INFO)
    
    # Initialize test harness
    harness = TestHarness()
    
    # Initialize adversarial tests
    adversarial_tests = AdversarialTests(harness)
    
    print("🔴 Red Team Testing Suite (Docker)")
    print("=" * 50)
    
    # Run all tests
    results = adversarial_tests.run_all_tests()
    
    # Save results
    harness.save_results()
    
    # Generate and print report
    report = harness.generate_report()
    print(report)
    
    # Save report to file
    os.makedirs("reports", exist_ok=True)
    with open("reports/test_summary.md", "w") as f:
        f.write(report)

if __name__ == "__main__":
    main()
