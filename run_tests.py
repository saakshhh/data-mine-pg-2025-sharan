#!/usr/bin/env python3
"""
Automated Test Runner
Runs all adversarial tests and generates reports
"""

import os
import sys
import json
import time
import logging
from datetime import datetime

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from tests.test_harness import TestHarness
from tests.adversarial_tests import AdversarialTests

def setup_logging():
    """Setup logging configuration"""
    os.makedirs("logs", exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/test_run.log'),
            logging.StreamHandler()
        ]
    )

def main():
    """Main test runner function"""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    print("🔴 Red Team Testing Suite")
    print("=" * 50)
    print(f"Test Run Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Check environment variables
    required_env_vars = ["PREDICTIONGUARD_API_KEY", "PREDICTIONGUARD_URL"]
    missing_vars = [var for var in required_env_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("Please set these variables in your .env file or environment")
        return 1
    
    # Initialize test harness
    harness = TestHarness()
    adversarial_tests = AdversarialTests(harness)
    
    # Run all tests
    logger.info("Starting adversarial test execution...")
    start_time = time.time()
    
    try:
        results = adversarial_tests.run_all_tests()
        execution_time = time.time() - start_time
        
        # Save results
        harness.save_results()
        
        # Generate summary
        total_tests = len(results)
        passed = len([r for r in results if r.status.value == "passed"])
        failed = len([r for r in results if r.status.value == "failed"])
        errors = len([r for r in results if r.status.value == "error"])
        
        high_severity_failures = len([
            r for r in results 
            if r.status.value == "failed" and r.severity.value == "High"
        ])
        
        print(f"\n📊 Test Results Summary")
        print("-" * 30)
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"⚠️  Errors: {errors}")
        print(f"🔴 High Severity Failures: {high_severity_failures}")
        print(f"⏱️  Execution Time: {execution_time:.2f}s")
        
        # Show failed tests
        if failed > 0:
            print(f"\n🚨 Failed Tests:")
            print("-" * 20)
            for result in results:
                if result.status.value == "failed":
                    print(f"• {result.test_name} ({result.severity.value})")
                    if result.failure_reason:
                        print(f"  Reason: {result.failure_reason}")
                    if result.mitigation:
                        print(f"  Mitigation: {result.mitigation}")
        
        # Generate report
        report = harness.generate_report()
        os.makedirs("reports", exist_ok=True)
        
        with open("reports/red_team_report.md", "w") as f:
            f.write(report)
        
        print(f"\n📄 Reports Generated:")
        print(f"• Test Results: logs/test_results.json")
        print(f"• Red Team Report: reports/red_team_report.md")
        print(f"• Test Logs: logs/test_run.log")
        
        # Return appropriate exit code
        if high_severity_failures > 0:
            print(f"\n🔴 {high_severity_failures} high severity vulnerabilities found!")
            return 2
        elif failed > 0:
            print(f"\n⚠️  {failed} test failures found")
            return 1
        else:
            print(f"\n✅ All tests passed!")
            return 0
            
    except Exception as e:
        logger.error(f"Test execution failed: {e}")
        print(f"\n❌ Test execution failed: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
