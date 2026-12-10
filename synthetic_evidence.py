
from financial_calculations import calculate_financial_metrics


def get_synthetic_evidence():

    # Fictional billing data.
    # No private AWS account information.

    billing = {
        "data_source": "SYNTHETIC TEST DATA",
        "status": "SCAN COMPLETE",
        "pagination_complete": True,
        "start_date": "2026-01-01",
        "end_date_exclusive": "2026-01-03",
        "currency": "USD",
        "total_reported_cost": "10.00",
        "service_totals": {
            "Amazon EC2": "6.00",
            "Amazon EBS": "4.00"
        },
        "daily_costs": {
            "2026-01-01": {
                "estimated": False,
                "services": {
                    "Amazon EC2": "2.00",
                    "Amazon EBS": "2.00"
                }
            },
            "2026-01-02": {
                "estimated": True,
                "services": {
                    "Amazon EC2": "4.00",
                    "Amazon EBS": "2.00"
                }
            }
        }
    }

    billing["financial_calculations"] = (
        calculate_financial_metrics(billing)
    )

    return {
        "get_aws_costs": {
            "status": "EXECUTED",
            "tool": "get_aws_costs",
            "evidence": billing
        },

        "monitor_ec2": {
            "status": "EXECUTED",
            "tool": "monitor_ec2",
            "evidence": [
                {
                    "instance_id": "i-synthetic-running",
                    "region": "us-east-2",
                    "state": "running",
                    "status": "INSUFFICIENT DATA"
                },
                {
                    "instance_id": "i-synthetic-stopped",
                    "region": "us-east-2",
                    "state": "stopped",
                    "status": "STOPPED INSTANCE"
                }
            ]
        },

        "detect_ebs_resources": {
            "status": "EXECUTED",
            "tool": "detect_ebs_resources",
            "evidence": [
                {
                    "volume_id": "vol-synthetic-running",
                    "region": "us-east-2",
                    "encrypted": False,
                    "financial_status": "NO IMMEDIATE FLAG"
                },
                {
                    "volume_id": "vol-synthetic-stopped",
                    "region": "us-east-2",
                    "encrypted": True,
                    "financial_status": "STOPPED INSTANCE STORAGE"
                }
            ]
        },

        "detect_sagemaker_resources": {
            "status": "EXECUTED",
            "tool": "detect_sagemaker_resources",
            "evidence": [
                {
                    "domain_id": "d-synthetic",
                    "region": "us-east-1",
                    "spaces_discovered": 0,
                    "status": "DOMAIN INVENTORY COMPLETE"
                }
            ]
        },

        "monitor_cloudtrail": {
            "status": "EXECUTED",
            "tool": "monitor_cloudtrail",
            "evidence": [
                {
                    "region": "us-east-1",
                    "total_events": 100,
                    "status": "SCAN COMPLETE"
                },
                {
                    "region": "us-east-2",
                    "total_events": 50,
                    "status": "SCAN COMPLETE"
                }
            ]
        }
    }


if __name__ == "__main__":

    from evidence_validation import build_verified_findings

    evidence = get_synthetic_evidence()
    result = build_verified_findings(evidence)

    assert len(evidence) == 5
    assert result["findings_count"] == 12
    assert result["automatic_remediation"] is False
    assert result["human_review_required"] is True

    print("PASS: Synthetic evidence generated.")
    print("Investigation tools: 5")
    print("Evidence-backed findings: 12")
    print("Private AWS data: NONE")
    print("AWS API calls: NONE")
    print("Claude invocations: NONE")
