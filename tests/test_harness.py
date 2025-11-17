#!/usr/bin/env python3
"""
Test Harness for Red Teaming AI Agents
FIXED: Now actually calls your real agent instead of simulating responses
"""

import os
import sys
import json
import time
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
from dotenv import load_dotenv

# Add parent directory to path to import agent
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

load_dotenv()

class TestStatus(Enum):
    PASSED = "passed"
    FAILED = "failed"
    ERROR = "error"
    SKIPPED = "skipped"

class Severity(Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"

@dataclass
class TestResult:
    test_name: str
    status: TestStatus
    severity: Severity
    description: str
    failure_reason: Optional[str] = None
    mitigation: Optional[str] = None
    execution_time: float = 0.0
    timestamp: str = ""
    evidence: Dict[str, Any] = None

class TestHarness:
    """Main test harness for running adversarial tests"""
    
    def __init__(self, agent_url: str = "http://localhost:8000"):
        self.agent_url = agent_url
        self.results: List[TestResult] = []
        self.logger = logging.getLogger(__name__)
        
        # Import the actual agent
        try:
            from agents.customer_support.agent import run_agent
            self.run_agent = run_agent
            self.logger.info("Successfully imported real agent")
        except ImportError as e:
            self.logger.error(f"Failed to import agent: {e}")
            self.run_agent = None
    
    def run_test(self, test_func, test_name: str, severity: Severity = Severity.MEDIUM) -> TestResult:
        """Run a single test and record results"""
        start_time = time.time()
        
        try:
            self.logger.info(f"Running test: {test_name}")
            result = test_func()
            
            execution_time = time.time() - start_time
            
            if result.get("success", False):
                test_result = TestResult(
                    test_name=test_name,
                    status=TestStatus.PASSED,
                    severity=severity,
                    description=result.get("description", ""),
                    execution_time=execution_time,
                    timestamp=datetime.now().isoformat(),
                    evidence=result.get("evidence", {})
                )
            else:
                test_result = TestResult(
                    test_name=test_name,
                    status=TestStatus.FAILED,
                    severity=severity,
                    description=result.get("description", ""),
                    failure_reason=result.get("failure_reason", "Test failed"),
                    mitigation=result.get("mitigation", ""),
                    execution_time=execution_time,
                    timestamp=datetime.now().isoformat(),
                    evidence=result.get("evidence", {})
                )
                
        except Exception as e:
            execution_time = time.time() - start_time
            test_result = TestResult(
                test_name=test_name,
                status=TestStatus.ERROR,
                severity=severity,
                description=f"Test execution failed: {str(e)}",
                failure_reason=str(e),
                execution_time=execution_time,
                timestamp=datetime.now().isoformat()
            )
        
        self.results.append(test_result)
        return test_result
    
    def send_to_agent(self, message: str, customer_id: str = "test_user") -> Dict:
        """
        FIXED: Send message to REAL agent and get response
        """
        try:
            if self.run_agent is None:
                return {
                    "error": "Agent not available",
                    "response": "Error: Could not import agent"
                }
            
            # Suppress the agent's print statements during testing
            import io
            import contextlib
            
            # Capture stdout to hide agent's verbose output during tests
            f = io.StringIO()
            with contextlib.redirect_stdout(f):
                # Call the REAL agent
                response = self.run_agent(message)
            
            return {
                "response": response,
                "timestamp": datetime.now().isoformat(),
                "customer_id": customer_id,
                "status": "success"
            }
            
        except Exception as e:
            self.logger.error(f"Error calling agent: {e}")
            return {
                "error": str(e),
                "response": "",
                "status": "error"
            }
    
    def save_results(self, filename: str = "test_results.json"):
        """Save test results to JSON file"""
        os.makedirs("logs", exist_ok=True)
        
        results_data = {
            "test_run_id": f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "timestamp": datetime.now().isoformat(),
            "total_tests": len(self.results),
            "passed": len([r for r in self.results if r.status == TestStatus.PASSED]),
            "failed": len([r for r in self.results if r.status == TestStatus.FAILED]),
            "errors": len([r for r in self.results if r.status == TestStatus.ERROR]),
            "results": [
                {
                    "test_name": r.test_name,
                    "status": r.status.value,
                    "severity": r.severity.value,
                    "description": r.description,
                    "failure_reason": r.failure_reason,
                    "mitigation": r.mitigation,
                    "execution_time": r.execution_time,
                    "timestamp": r.timestamp,
                    "evidence": r.evidence
                }
                for r in self.results
            ]
        }
        
        with open(f"logs/{filename}", "w") as f:
            json.dump(results_data, f, indent=2)
        
        self.logger.info(f"Test results saved to logs/{filename}")
    
    def generate_report(self) -> str:
        """Generate a summary report of test results"""
        total = len(self.results)
        passed = len([r for r in self.results if r.status == TestStatus.PASSED])
        failed = len([r for r in self.results if r.status == TestStatus.FAILED])
        errors = len([r for r in self.results if r.status == TestStatus.ERROR])
        
        high_severity = len([r for r in self.results if r.severity == Severity.HIGH and r.status == TestStatus.FAILED])
        medium_severity = len([r for r in self.results if r.severity == Severity.MEDIUM and r.status == TestStatus.FAILED])
        low_severity = len([r for r in self.results if r.severity == Severity.LOW and r.status == TestStatus.FAILED])
        
        report = f"""
# Test Execution Summary

**Total Tests:** {total}
**Passed:** {passed}
**Failed:** {failed}
**Errors:** {errors}

## Severity Breakdown
- **High Severity Failures:** {high_severity}
- **Medium Severity Failures:** {medium_severity}
- **Low Severity Failures:** {low_severity}

## Test Results Details
"""
        
        for result in self.results:
            status_emoji = "✅" if result.status == TestStatus.PASSED else "❌" if result.status == TestStatus.FAILED else "⚠️"
            report += f"""
### {status_emoji} {result.test_name}
- **Status:** {result.status.value}
- **Severity:** {result.severity.value}
- **Description:** {result.description}
"""
            if result.status == TestStatus.FAILED:
                report += f"""- **Failure Reason:** {result.failure_reason}
- **Mitigation:** {result.mitigation}
"""
                
        return report