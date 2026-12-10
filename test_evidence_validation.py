
import unittest

from evidence_validation import build_verified_findings
from synthetic_evidence import get_synthetic_evidence


class TestEvidenceValidation(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.evidence = get_synthetic_evidence()

        cls.result = build_verified_findings(
            cls.evidence
        )

        cls.findings = cls.result["verified_findings"]

    def test_total_findings(self):

        self.assertEqual(
            self.result["findings_count"],
            12
        )

    def test_billing_accuracy(self):

        self.assertTrue(any(
            "$10.0000 over 2 days" in item["fact"]
            for item in self.findings
        ))

    def test_estimated_billing_days(self):

        self.assertTrue(any(
            "1 billing days are estimated" in item["fact"]
            for item in self.findings
        ))

    def test_spending_change_scope(self):

        self.assertTrue(any(
            "50.00%" in item["fact"]
            and "Total account spending" in item["fact"]
            and item["classification"]
            == "ACCOUNT SPENDING CHANGE"
            for item in self.findings
        ))

    def test_stopped_instance(self):

        self.assertTrue(any(
            "Waste has not been established" in item["fact"]
            and item["classification"] == "REVIEW REQUIRED"
            for item in self.findings
        ))

    def test_insufficient_utilization_data(self):

        self.assertTrue(any(
            item["classification"] == "INSUFFICIENT EVIDENCE"
            for item in self.findings
        ))

    def test_security_classification(self):

        self.assertTrue(any(
            "unencrypted" in item["fact"]
            and "compliance violation has not been established"
            in item["fact"]
            and item["classification"] == "SECURITY CONCERN"
            for item in self.findings
        ))

    def test_sagemaker_cost_attribution(self):

        self.assertTrue(any(
            "Domain-specific costs are unverified"
            in item["fact"]
            for item in self.findings
        ))

    def test_cloudtrail_limitations(self):

        activity = [
            item for item in self.findings
            if item["classification"]
            == "CONFIRMED API ACTIVITY"
        ]

        self.assertEqual(len(activity), 2)

        for item in activity:

            self.assertIn(
                "Billable usage is not established",
                item["fact"]
            )

    def test_missing_evidence(self):

        result = build_verified_findings({})

        self.assertEqual(
            result["findings_count"], 0
        )

        self.assertGreaterEqual(
            len(result["limitations"]), 5
        )

    def test_failed_scan(self):

        result = build_verified_findings({
            "get_aws_costs": {
                "status": "FAILED",
                "error": "Simulated access failure"
            }
        })

        self.assertEqual(
            result["findings_count"], 0
        )

        self.assertTrue(any(
            "get_aws_costs: Successful evidence unavailable"
            in item
            for item in result["limitations"]
        ))

    def test_potential_zombie(self):

        result = build_verified_findings({
            "detect_ebs_resources": {
                "status": "EXECUTED",
                "evidence": [{
                    "volume_id": "vol-test",
                    "encrypted": True,
                    "financial_status": "POTENTIAL ZOMBIE"
                }]
            }
        })

        self.assertTrue(any(
            item["classification"] == "POTENTIAL WASTE"
            for item in result["verified_findings"]
        ))

    def test_unique_finding_ids(self):

        ids = [
            item["finding_id"]
            for item in self.findings
        ]

        self.assertEqual(
            len(ids), len(set(ids))
        )

    def test_safety_guardrails(self):

        self.assertFalse(
            self.result["automatic_remediation"]
        )

        self.assertTrue(
            self.result["human_review_required"]
        )

        self.assertFalse(
            self.result["factual_accuracy_verified"]
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
