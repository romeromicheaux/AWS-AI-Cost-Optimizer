
import unittest
from copy import deepcopy
from financial_calculations import calculate_financial_metrics


class TestFinancialCalculations(unittest.TestCase):

    def setUp(self):
        self.billing = {
            "status": "SCAN COMPLETE",
            "pagination_complete": True,
            "start_date": "2026-12-01",
            "end_date_exclusive": "2026-12-03",
            "total_reported_cost": "10.00",
            "service_totals": {
                "Amazon EC2": "6.00",
                "Amazon EBS": "4.00"
            },
            "daily_costs": {
                "2026-12-01": {
                    "estimated": False,
                    "services": {
                        "Amazon EC2": "2.00",
                        "Amazon EBS": "2.00"
                    }
                },
                "2026-12-02": {
                    "estimated": True,
                    "services": {
                        "Amazon EC2": "4.00",
                        "Amazon EBS": "2.00"
                    }
                }
            }
        }

    def test_correct_calculations(self):
        result = calculate_financial_metrics(self.billing)

        self.assertEqual(result["billing_days"], 2)
        self.assertEqual(result["estimated_billing_days"], 1)
        self.assertEqual(result["total_reported_cost_usd"], "10.0000")
        self.assertEqual(result["average_daily_cost_usd"], "5.0000")
        self.assertEqual(result["projected_30_day_cost_usd"], "150.00")
        self.assertEqual(result["annualized_cost_usd"], "1825.00")

        self.assertEqual(
            result["service_metrics"]["Amazon EC2"]["percentage_of_total"],
            "60.00"
        )

        self.assertEqual(
            result["daily_changes"][0]["percentage_change"],
            "50.00"
        )

    def test_incomplete_scan(self):
        data = deepcopy(self.billing)
        data["status"] = "SCAN FAILED"

        with self.assertRaises(ValueError):
            calculate_financial_metrics(data)

    def test_incomplete_pagination(self):
        data = deepcopy(self.billing)
        data["pagination_complete"] = False

        with self.assertRaises(ValueError):
            calculate_financial_metrics(data)

    def test_incorrect_service_total(self):
        data = deepcopy(self.billing)
        data["service_totals"]["Amazon EC2"] = "99.00"

        with self.assertRaises(ValueError):
            calculate_financial_metrics(data)

    def test_incorrect_daily_total(self):
        data = deepcopy(self.billing)
        data["daily_costs"]["2026-12-01"]["services"]["Amazon EC2"] = "99.00"

        with self.assertRaises(ValueError):
            calculate_financial_metrics(data)

    def test_invalid_billing_period(self):
        data = deepcopy(self.billing)
        data["end_date_exclusive"] = data["start_date"]

        with self.assertRaises(ValueError):
            calculate_financial_metrics(data)

    def test_zero_spending(self):
        data = deepcopy(self.billing)
        data["total_reported_cost"] = "0.00"

        for service in data["service_totals"]:
            data["service_totals"][service] = "0.00"

        for day in data["daily_costs"].values():
            for service in day["services"]:
                day["services"][service] = "0.00"

        result = calculate_financial_metrics(data)

        self.assertEqual(result["annualized_cost_usd"], "0.00")
        self.assertIsNone(
            result["daily_changes"][0]["percentage_change"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
