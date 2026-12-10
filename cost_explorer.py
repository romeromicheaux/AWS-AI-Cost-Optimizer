
import boto3
import json
import os
import re

from decimal import Decimal
from datetime import date, timedelta
from botocore.exceptions import BotoCoreError, ClientError


AWS_PROFILE = "zombie-detector"
REGION = "us-east-1"
MONITORING_DAYS = 7


def get_aws_costs():

    try:

        expected_account = os.getenv(
            "FINOPS_EXPECTED_ACCOUNT", ""
        ).strip()

        if not expected_account:

            raise ValueError(
                "FINOPS_EXPECTED_ACCOUNT is not configured. "
                "Execution stopped."
            )

        if not re.fullmatch(
            r"[0-9]{12}", expected_account
        ):

            raise ValueError(
                "FINOPS_EXPECTED_ACCOUNT must contain "
                "exactly 12 digits. Execution stopped."
            )

        session = boto3.Session(
            profile_name=AWS_PROFILE,
            region_name=REGION
        )

        sts = session.client("sts")
        account = sts.get_caller_identity()["Account"]

        if account != expected_account:

            raise ValueError(
                "Incorrect AWS account. Execution stopped."
            )

        client = session.client("ce")

        end_date = date.today()
        start_date = end_date - timedelta(
            days=MONITORING_DAYS
        )

        request = {
            "TimePeriod": {
                "Start": start_date.isoformat(),
                "End": end_date.isoformat()
            },
            "Granularity": "DAILY",
            "Metrics": ["UnblendedCost"],
            "GroupBy": [
                {
                    "Type": "DIMENSION",
                    "Key": "SERVICE"
                }
            ]
        }

        daily_costs = {}
        service_totals = {}
        total_cost = Decimal("0")
        page_count = 0

        print("=" * 60)
        print("AWS COST EXPLORER - LIVE FINANCIAL DATA")
        print("=" * 60)

        print(f"Account: ********{account[-4:]}")
        print(f"Period: {start_date} to {end_date}")
        print("End date: Exclusive")

        # Retrieve all available billing pages

        while True:

            response = client.get_cost_and_usage(
                **request
            )

            page_count += 1

            for day in response["ResultsByTime"]:

                billing_date = day["TimePeriod"]["Start"]

                if billing_date not in daily_costs:

                    daily_costs[billing_date] = {
                        "estimated": day["Estimated"],
                        "services": {}
                    }

                daily_costs[billing_date]["estimated"] = (
                    daily_costs[billing_date]["estimated"]
                    or day["Estimated"]
                )

                for group in day["Groups"]:

                    service = group["Keys"][0]

                    cost = Decimal(
                        group["Metrics"]["UnblendedCost"]["Amount"]
                    )

                    unit = group["Metrics"]["UnblendedCost"]["Unit"]

                    if unit != "USD":

                        raise ValueError(
                            f"Unexpected billing currency: {unit}"
                        )

                    total_cost += cost

                    services = daily_costs[billing_date]["services"]

                    services[service] = (
                        services.get(service, Decimal("0"))
                        + cost
                    )

                    service_totals[service] = (
                        service_totals.get(service, Decimal("0"))
                        + cost
                    )

            next_token = response.get("NextPageToken")

            if not next_token:
                break

            request["NextPageToken"] = next_token

        # Display daily financial activity

        for billing_date, details in sorted(daily_costs.items()):

            print(f"\nDate: {billing_date}")
            print(f"Estimated: {details['estimated']}")

            for service, cost in details["services"].items():

                if cost != 0:
                    print(f"  {service}: ${cost:.4f}")

        print("\n" + "=" * 60)
        print("SERVICE COST SUMMARY")
        print("=" * 60)

        for service, cost in sorted(
            service_totals.items(),
            key=lambda item: item[1],
            reverse=True
        ):

            if cost != 0:
                print(f"{service}: ${cost:.4f}")

        findings = {
            "data_source": "Live AWS Cost Explorer",
            "account": f"********{account[-4:]}",
            "start_date": start_date.isoformat(),
            "end_date_exclusive": end_date.isoformat(),
            "monitoring_days": MONITORING_DAYS,
            "currency": "USD",
            "billing_metric": "UnblendedCost",
            "total_reported_cost": str(total_cost),
            "pages_retrieved": page_count,
            "pagination_complete": True,
            "service_totals": {
                service: str(cost)
                for service, cost in service_totals.items()
                if cost != 0
            },
            "daily_costs": {
                billing_date: {
                    "estimated": details["estimated"],
                    "services": {
                        service: str(cost)
                        for service, cost in details["services"].items()
                        if cost != 0
                    }
                }
                for billing_date, details in daily_costs.items()
            },
            "status": "SCAN COMPLETE"
        }

        print("\n" + "=" * 60)
        print("COST EXPLORER INVESTIGATION FINDINGS")
        print("=" * 60)

        print(json.dumps(findings, indent=4))

        print("\n" + "=" * 60)
        print(f"Total reported cost: ${total_cost:.4f}")
        print(f"Pages retrieved: {page_count}")
        print("Pagination complete: YES")
        print("Automatic remediation: DISABLED")
        print("Human approval: REQUIRED")
        print("Infrastructure changes: NONE")
        print("=" * 60)

        return findings

    except (BotoCoreError, ClientError, ValueError) as error:

        print(f"Cost Explorer investigation failed: {error}")

        return {
            "data_source": "Live AWS Cost Explorer",
            "status": "SCAN FAILED",
            "pagination_complete": False,
            "error": str(error)
        }


if __name__ == "__main__":
    get_aws_costs()
