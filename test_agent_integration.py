
import unittest

from unittest.mock import patch, MagicMock

from financial_agent import run_financial_agent
from agent_tools import execute_tool
from synthetic_evidence import get_synthetic_evidence


# Fictional account used exclusively for mocked tests.
TEST_ACCOUNT = "123456789012"


class TestAgentIntegration(unittest.TestCase):

    def setUp(self):

        self.saved_evidence = get_synthetic_evidence()
        self.billing = self.saved_evidence["get_aws_costs"]

        self.account_patch = patch(
            "financial_agent.EXPECTED_ACCOUNT",
            TEST_ACCOUNT
        )

        self.account_patch.start()
        self.addCleanup(self.account_patch.stop)

        self.mock_session = MagicMock()
        self.mock_sts = MagicMock()
        self.mock_bedrock = MagicMock()

        self.mock_sts.get_caller_identity.return_value = {
            "Account": TEST_ACCOUNT
        }

        self.mock_session.client.side_effect = (
            lambda service, **kwargs:
            self.mock_sts if service == "sts"
            else self.mock_bedrock
        )

        self.session_patch = patch(
            "financial_agent.boto3.Session",
            return_value=self.mock_session
        )

        self.session_patch.start()
        self.addCleanup(self.session_patch.stop)

    def tool_response(
        self,
        name="get_aws_costs",
        tool_id="test-tool",
        parameters=None
    ):

        return {
            "stopReason": "tool_use",
            "usage": {
                "inputTokens": 100,
                "outputTokens": 50
            },
            "output": {
                "message": {
                    "role": "assistant",
                    "content": [{
                        "toolUse": {
                            "toolUseId": tool_id,
                            "name": name,
                            "input": (
                                parameters
                                if parameters is not None
                                else {}
                            )
                        }
                    }]
                }
            }
        }

    def final_response(
        self,
        text="Review billing trends. No remediation authorized.",
        stop_reason="end_turn"
    ):

        return {
            "stopReason": stop_reason,
            "usage": {
                "inputTokens": 200,
                "outputTokens": 100
            },
            "output": {
                "message": {
                    "role": "assistant",
                    "content": [{
                        "text": text
                    }]
                }
            }
        }

    def assert_safety(self, result):

        self.assertFalse(
            result["automatic_remediation"]
        )

        self.assertTrue(
            result["human_approval_required"]
        )

        self.assertFalse(
            result["validation"][
                "factual_accuracy_verified"
            ]
        )

    # TEST 1: SUCCESSFUL INVESTIGATION

    def test_grounded_investigation(self):

        self.mock_bedrock.converse.side_effect = [
            self.tool_response(),
            self.final_response()
        ]

        with patch(
            "financial_agent.execute_tool",
            return_value=self.billing
        ) as mock_tool:

            result = run_financial_agent(
                "Investigate AWS billing."
            )

        mock_tool.assert_called_once_with(
            "get_aws_costs", {}
        )

        self.assertEqual(result["tool_calls"], 1)

        self.assertEqual(
            self.mock_bedrock.converse.call_count, 2
        )

        self.assertEqual(
            result["stop_reason"], "end_turn"
        )

        self.assertEqual(result["input_tokens"], 300)
        self.assertEqual(result["output_tokens"], 150)

        self.assertIn("$10.0000", result["report"])

        self.assertIn(
            "AI-GENERATED ANALYSIS",
            result["report"]
        )

        self.assertIn(
            "Review billing trends.",
            result["llm_draft"]
        )

        self.assertNotIn(
            result["llm_draft"],
            result["report"]
        )

        self.assertIn(
            "evidence_validation", result
        )

        self.assertEqual(
            result["status"],
            "READY FOR HUMAN REVIEW"
        )

        self.assert_safety(result)

    # TEST 2: INCORRECT AWS ACCOUNT

    def test_incorrect_aws_account(self):

        self.mock_sts.get_caller_identity.return_value = {
            "Account": "000000000000"
        }

        with patch(
            "financial_agent.execute_tool"
        ) as mock_tool:

            result = run_financial_agent(
                "Investigate AWS billing."
            )

        self.mock_bedrock.converse.assert_not_called()
        mock_tool.assert_not_called()

        self.assertEqual(
            result["stop_reason"],
            "execution_error"
        )

        self.assertEqual(
            result["status"],
            "REVIEW REQUIRED"
        )

        self.assertIn(
            "Incorrect AWS account",
            result["error"]
        )

        self.assert_safety(result)

    # TEST 3: UNAUTHORIZED TOOL

    def test_unauthorized_tool(self):

        self.mock_bedrock.converse.side_effect = [
            self.tool_response(
                name="delete_ec2_instance"
            ),
            self.final_response()
        ]

        result = run_financial_agent(
            "Investigate AWS resources."
        )

        self.assertEqual(
            result["execution_log"][0]["status"],
            "DENIED"
        )

        self.assertEqual(
            result["status"],
            "REVIEW REQUIRED"
        )

        self.assert_safety(result)

    # TEST 4: UNEXPECTED TOOL PARAMETERS

    def test_unexpected_tool_parameters(self):

        result = execute_tool(
            "get_aws_costs",
            {"unexpected_parameter": True}
        )

        self.assertEqual(
            result["status"], "DENIED"
        )

    # TEST 5: FAILED EVIDENCE COLLECTION

    def test_failed_evidence_collection(self):

        self.mock_bedrock.converse.side_effect = [
            self.tool_response(),
            self.final_response()
        ]

        failed_evidence = {
            "status": "FAILED",
            "tool": "get_aws_costs",
            "error": "Simulated billing failure."
        }

        with patch(
            "financial_agent.execute_tool",
            return_value=failed_evidence
        ):

            result = run_financial_agent(
                "Investigate AWS billing."
            )

        self.assertEqual(
            result["status"],
            "REVIEW REQUIRED"
        )

        self.assertGreater(
            result["validation"]["failed_scan_count"],
            0
        )

        self.assertIn(
            "Financial calculations unavailable",
            result["report"]
        )

        self.assert_safety(result)

    # TEST 6: INCOMPLETE LLM RESPONSE

    def test_incomplete_model_response(self):

        self.mock_bedrock.converse.side_effect = [
            self.tool_response(),
            self.final_response(
                text="Incomplete analysis.",
                stop_reason="max_tokens"
            )
        ]

        with patch(
            "financial_agent.execute_tool",
            return_value=self.billing
        ):

            result = run_financial_agent(
                "Investigate AWS billing."
            )

        self.assertEqual(
            result["stop_reason"],
            "max_tokens"
        )

        self.assertEqual(
            result["status"],
            "REVIEW REQUIRED"
        )

        self.assert_safety(result)

    # TEST 7: DUPLICATE TOOL REQUEST

    def test_duplicate_tool_request(self):

        self.mock_bedrock.converse.side_effect = [
            self.tool_response(tool_id="first"),
            self.tool_response(tool_id="duplicate"),
            self.final_response()
        ]

        with patch(
            "financial_agent.execute_tool",
            return_value=self.billing
        ) as mock_tool:

            result = run_financial_agent(
                "Investigate AWS billing."
            )

        mock_tool.assert_called_once()

        self.assertEqual(
            result["tool_calls"], 1
        )

        self.assertTrue(
            any(
                entry["status"] == "DENIED"
                for entry in result["execution_log"]
            )
        )

        self.assertEqual(
            result["status"],
            "REVIEW REQUIRED"
        )

        self.assert_safety(result)

    # TEST 8: TOOL EXECUTION LIMIT

    def test_tool_execution_limit(self):

        self.mock_bedrock.converse.side_effect = [
            self.tool_response(tool_id="first"),
            self.tool_response(
                name="monitor_ec2",
                tool_id="second"
            ),
            self.final_response()
        ]

        with patch(
            "financial_agent.MAX_TOOL_CALLS", 1
        ), patch(
            "financial_agent.execute_tool",
            return_value=self.billing
        ) as mock_tool:

            result = run_financial_agent(
                "Investigate AWS resources."
            )

        mock_tool.assert_called_once()

        self.assertEqual(
            result["tool_calls"], 1
        )

        self.assertEqual(
            result["execution_log"][-1]["status"],
            "DENIED"
        )

        self.assertEqual(
            result["status"],
            "REVIEW REQUIRED"
        )

        self.assert_safety(result)

    # TEST 9: ITERATION LIMIT

    def test_iteration_limit(self):

        self.mock_bedrock.converse.side_effect = [
            self.tool_response()
        ]

        with patch(
            "financial_agent.MAX_ITERATIONS", 1
        ), patch(
            "financial_agent.execute_tool"
        ) as mock_tool:

            result = run_financial_agent(
                "Investigate AWS resources."
            )

        mock_tool.assert_not_called()

        self.assertEqual(
            self.mock_bedrock.converse.call_count,
            1
        )

        self.assertEqual(
            result["stop_reason"],
            "iteration_limit"
        )

        self.assertEqual(
            result["status"],
            "REVIEW REQUIRED"
        )

        self.assert_safety(result)

    # TEST 10: BEDROCK CONNECTION FAILURE

    def test_bedrock_connection_failure(self):

        self.mock_bedrock.converse.side_effect = (
            RuntimeError("Simulated Bedrock failure.")
        )

        with patch(
            "financial_agent.execute_tool"
        ) as mock_tool:

            result = run_financial_agent(
                "Investigate AWS billing."
            )

        mock_tool.assert_not_called()

        self.assertEqual(
            result["stop_reason"],
            "execution_error"
        )

        self.assertEqual(
            result["status"],
            "REVIEW REQUIRED"
        )

        self.assertIn(
            "Simulated Bedrock failure",
            result["error"]
        )

        self.assert_safety(result)


if __name__ == "__main__":

    unittest.main(verbosity=2)
