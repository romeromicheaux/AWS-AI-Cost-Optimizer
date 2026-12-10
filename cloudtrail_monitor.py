import boto3
import json
from datetime import datetime, timedelta, timezone
from collections import Counter
from botocore.exceptions import BotoCoreError, ClientError

AWS_PROFILE = "zombie-detector"
REGIONS = ["us-east-1", "us-east-2"]
MONITORING_DAYS = 7


def monitor_cloudtrail():

    results = []

    session = boto3.Session(profile_name=AWS_PROFILE)

    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(days=MONITORING_DAYS)

    print("=" * 60)
    print("CLOUDTRAIL - AWS ACTIVITY ANALYSIS")
    print("=" * 60)

    for region in REGIONS:

        print(f"\nScanning region: {region}")

        try:
            cloudtrail = session.client(
                "cloudtrail",
                region_name=region
            )

            event_counts = Counter()
            service_counts = Counter()
            total_events = 0

            paginator = cloudtrail.get_paginator("lookup_events")

            for page in paginator.paginate(
                StartTime=start_time,
                EndTime=end_time
            ):
                for event in page["Events"]:

                    total_events += 1

                    event_counts[event["EventName"]] += 1

                    service_counts[
                        event.get("EventSource", "Unknown")
                    ] += 1

            finding = {
                "region": region,
                "monitoring_days": MONITORING_DAYS,
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat(),
                "total_events": total_events,
                "top_services": dict(
                    service_counts.most_common(10)
                ),
                "top_api_activities": dict(
                    event_counts.most_common(10)
                ),
                "data_source": "Live AWS CloudTrail",
                "status": "SCAN COMPLETE"
            }

            results.append(finding)

            print(f"Total events: {total_events}")

            print("\nTOP AWS SERVICES")
            print("-" * 60)

            for service, count in service_counts.most_common(10):
                print(f"{service}: {count} events")

            print("\nTOP API ACTIVITIES")
            print("-" * 60)

            for event, count in event_counts.most_common(10):
                print(f"{event}: {count}")

            if total_events == 0:
                print("No management events found.")

        except (BotoCoreError, ClientError) as error:

            print(f"Scan failed in {region}: {error}")

            results.append({
                "region": region,
                "status": "SCAN FAILED",
                "error": str(error)
            })

    print("\n" + "=" * 60)
    print("CLOUDTRAIL INVESTIGATION FINDINGS")
    print("=" * 60)

    print(json.dumps(results, indent=4))

    print("\nAutomatic remediation: DISABLED")
    print("Human approval: REQUIRED")
    print("Infrastructure changes: NONE")

    return results


if __name__ == "__main__":
    monitor_cloudtrail()
