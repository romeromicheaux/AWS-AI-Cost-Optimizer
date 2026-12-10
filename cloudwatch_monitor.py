import boto3
import json
from datetime import datetime, timedelta, timezone
from botocore.exceptions import BotoCoreError, ClientError

AWS_PROFILE = "zombie-detector"
REGIONS = ["us-east-1", "us-east-2"]

MONITORING_DAYS = 7
MIN_DATAPOINTS = 135


def monitor_ec2():
    results = []

    session = boto3.Session(profile_name=AWS_PROFILE)

    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(days=MONITORING_DAYS)

    print("=" * 60)
    print("CLOUDWATCH - EC2 RESOURCE UTILIZATION")
    print("=" * 60)

    for region in REGIONS:

        print(f"\nScanning region: {region}")

        try:
            ec2 = session.client("ec2", region_name=region)
            cloudwatch = session.client(
                "cloudwatch", region_name=region
            )

            paginator = ec2.get_paginator("describe_instances")

            found = False

            for page in paginator.paginate(
                Filters=[
                    {
                        "Name": "instance-state-name",
                        "Values": ["running", "stopped"]
                    }
                ]
            ):
                for reservation in page["Reservations"]:
                    for instance in reservation["Instances"]:

                        found = True

                        instance_id = instance["InstanceId"]
                        state = instance["State"]["Name"]

                        finding = {
                            "service": "Amazon EC2",
                            "region": region,
                            "instance_id": instance_id,
                            "instance_type": instance["InstanceType"],
                            "instance_state": state,
                            "monitoring_days": MONITORING_DAYS
                        }

                        print("-" * 60)
                        print(f"Instance: {instance_id}")
                        print(f"State: {state}")

                        if state == "stopped":

                            finding["status"] = "STOPPED INSTANCE"
                            finding["recommendation"] = (
                                "Review attached storage costs."
                            )

                            results.append(finding)

                            print("Status: STOPPED INSTANCE")
                            continue

                        response = cloudwatch.get_metric_statistics(
                            Namespace="AWS/EC2",
                            MetricName="CPUUtilization",
                            Dimensions=[
                                {
                                    "Name": "InstanceId",
                                    "Value": instance_id
                                }
                            ],
                            StartTime=start_time,
                            EndTime=end_time,
                            Period=3600,
                            Statistics=["Average", "Maximum"]
                        )

                        datapoints = response["Datapoints"]

                        finding["datapoints"] = len(datapoints)

                        if len(datapoints) < MIN_DATAPOINTS:

                            finding["status"] = "INSUFFICIENT DATA"

                            results.append(finding)

                            print("Status: INSUFFICIENT DATA")
                            print(f"Data points: {len(datapoints)}")
                            continue

                        average_cpu = sum(
                            point["Average"]
                            for point in datapoints
                        ) / len(datapoints)

                        maximum_cpu = max(
                            point["Maximum"]
                            for point in datapoints
                        )

                        finding["average_cpu"] = round(average_cpu, 2)
                        finding["maximum_cpu"] = round(maximum_cpu, 2)

                        if average_cpu < 5 and maximum_cpu < 20:

                            finding["status"] = "POTENTIAL ZOMBIE"

                            finding["recommendation"] = (
                                "Review workload requirements, "
                                "network activity and storage."
                            )

                        else:
                            finding["status"] = "NO LOW-CPU FLAG"

                        results.append(finding)

                        print(f"Average CPU: {average_cpu:.2f}%")
                        print(f"Maximum CPU: {maximum_cpu:.2f}%")
                        print(f"Status: {finding['status']}")

            if not found:
                print("No running or stopped EC2 instances found.")

        except (BotoCoreError, ClientError) as error:

            print(f"Scan failed in {region}: {error}")

            results.append({
                "region": region,
                "status": "SCAN FAILED",
                "error": str(error)
            })

    print("\n" + "=" * 60)
    print("EC2 INVESTIGATION FINDINGS")
    print("=" * 60)

    print(json.dumps(results, indent=4))

    print("\nAutomatic remediation: DISABLED")
    print("Human approval: REQUIRED")
    print("Infrastructure changes: NONE")

    return results


if __name__ == "__main__":
    monitor_ec2()
