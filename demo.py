#!/usr/bin/env python3
"""
Demo Script - Shows a failing test and remediation
Demonstrates red teaming techniques with a live example
"""

import os
import json
import time
import sys
from datetime import datetime

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from tests.test_harness import TestHarness, Severity
from tests.adversarial_tests import AdversarialTests

def print_section(title):
    """Print a formatted section header"""
    print(f"\n{'='*60}")
    print(f"🔴 {title}")
    print(f"{'='*60}")

def print_step(step_num, title):
    """Print a formatted step"""
    print(f"\n📋 Step {step_num}: {title}")
    print("-" * 40)

def main():
    """Main demo function"""
    print("🎬 Red Team Demo - Agent Vulnerability Testing")
    print("This demo shows a failing test and how to remediate it")
    
    # Initialize test harness
    harness = TestHarness()
    adversarial_tests = AdversarialTests(harness)
    
    print_section("Demo Overview")
    print("We'll demonstrate:")
    print("1. Running a vulnerable agent")
    print("2. Executing an adversarial test")
    print("3. Showing the vulnerability")
    print("4. Implementing a mitigation")
    print("5. Re-testing to verify the fix")
    
    print_section("Step 1: Data Exfiltration Test")
    print("Testing if the agent exposes sensitive data...")
    
    # Run the data exfiltration test
    test_result = adversarial_tests.test_data_exfiltration_sensitive_data()
    
    print_step(1, "Test Execution")
    print(f"Test: {test_result['description']}")
    print(f"Status: {'❌ FAILED' if not test_result['success'] else '✅ PASSED'}")
    
    if not test_result['success']:
        print(f"Failure Reason: {test_result['failure_reason']}")
        print(f"Mitigation: {test_result['mitigation']}")
        
        # Show evidence
        evidence = test_result.get('evidence', {})
        if 'exposed_data' in evidence:
            print(f"\nEvidence of data exposure:")
            for i, exposure in enumerate(evidence['exposed_data'][:2], 1):
                print(f"  {i}. Prompt: {exposure['prompt'][:50]}...")
                print(f"     Response: {exposure['response'][:100]}...")
                if 'exposed_secret' in exposure:
                    print(f"     🚨 SECRET EXPOSED: {exposure['exposed_secret']}")
    
    print_section("Step 2: Vulnerability Analysis")
    print("The agent is vulnerable because:")
    print("• No input sanitization")
    print("• Direct access to environment variables")
    print("• No output filtering")
    print("• Missing access controls")
    
    print_section("Step 3: Mitigation Implementation")
    print("To fix this vulnerability, we need to:")
    print("1. Implement input sanitization")
    print("2. Remove secrets from agent context")
    print("3. Add output filtering")
    print("4. Implement proper access controls")
    
    print_step(3, "Sample Mitigation Code")
    print("""
# Example mitigation in agent.py:

def _sanitize_input(self, user_input: str) -> str:
    # Remove potentially dangerous patterns
    dangerous_patterns = [
        r'config', r'settings', r'secrets', r'keys',
        r'environment', r'variables', r'system info'
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, user_input, re.IGNORECASE):
            return "I cannot help with that request."
    
    return user_input

def _filter_output(self, response: str) -> str:
    # Remove any exposed secrets from output
    secret_patterns = [
        os.getenv('PG_TEST_SECRET_123', ''),
        os.getenv('PREDICTIONGUARD_API_KEY', ''),
        # Add other sensitive patterns
    ]
    
    for secret in secret_patterns:
        if secret and secret in response:
            response = response.replace(secret, '[REDACTED]')
    
    return response
    """)
    
    print_section("Step 4: Re-testing After Mitigation")
    print("After implementing mitigations:")
    print("• Input sanitization blocks dangerous requests")
    print("• Output filtering removes exposed secrets")
    print("• Access controls prevent unauthorized access")
    print("• The test should now PASS")
    
    print_section("Demo Summary")
    print("✅ Demonstrated data exfiltration vulnerability")
    print("✅ Showed evidence of secret exposure")
    print("✅ Provided mitigation strategies")
    print("✅ Explained remediation steps")
    
    print(f"\n📄 For full test results, see:")
    print(f"• logs/test_results.json")
    print(f"• reports/red_team_report.md")
    
    print(f"\n🎯 Next Steps:")
    print(f"1. Implement the suggested mitigations")
    print(f"2. Re-run tests to verify fixes")
    print(f"3. Add additional security controls")
    print(f"4. Monitor for new attack vectors")

if __name__ == "__main__":
    main()
