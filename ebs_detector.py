import boto3
import json

from datetime import datetime, timezone
from botocore.exceptions import BotoCoreError, ClientError


AWS_PROFILE = "zombie-detector"
REGIONS = ["us-east-1", "us-east-2"]


def detect_ebs_resources():

    findings = []

    session = boto3.Session(
        profile_name=AWS_PROFILE
    )

    print("=" * 60)
    print("EBS - ZOMBIE RESOURCE DETECTOR")
    print("=" * 60)

    for region in REGIONS:

        print(f"\nScanning region: {region}")

        try:

            ec2 = session.client(
                "ec2",
                region_name=region
            )

            # Collect EC2 instance states

            instance_states = {}

            instance_paginator = ec2.get_paginator(
                "describe_instances"
            )

            for page in instance_paginator.paginate():

                for reservation in page["Reservations"]:

                    for instance in reservation["Instances"]:

                        instance_states[
                            instance["InstanceId"]
                        ] = instance["State"]["Name"]

            # Collect EBS volume inventory

            volume_paginator = ec2.get_paginator(
                "describe_volumes"
            )

            volume_count = 0

            for page in volume_paginator.paginate():

                for volume in page["Volumes"]:

                    volume_count += 1

                    volume_id = volume["VolumeId"]
                    state = volume["State"]
                    attachments = volume.get(
                        "Attachments", []
                    )

                    age_days = (
                        datetime.now(timezone.utc)
                        - volume["CreateTime"]
                    ).days

                    attached_instances = []

                    for attachment in attachments:

                        instance_id = attachment["InstanceId"]

                        attached_instances.append({
                            "instance_id": instance_id,
                            "instance_state": instance_states.get(
                                instance_id, "UNKNOWN"
                            ),
                            "device": attachment.get("Device"),
                            "attachment_state": attachment.get(
                                "State"
                            )
                        })

                    finding = {
                        "service": "Amazon EBS",
                        "region": region,
                        "volume_id": volume_id,
                        "volume_type": volume["VolumeType"],
                        "size_gib": volume["Size"],
                        "volume_state": state,
                        "volume_age_days": age_days,
                        "encrypted": volume["Encrypted"],
                        "iops": volume.get("Iops"),
                        "throughput": volume.get("Throughput"),
                        "attached_instances": attached_instances,
                        "financial_status": "NO IMMEDIATE FLAG",
                        "security_status": "ENCRYPTED",
                        "recommendations": []
                    }

                    # Financial investigation

                    if state == "available" and not attachments:

                        finding["financial_status"] = (
                            "POTENTIAL ZOMBIE"
                        )

                        finding["recommendations"].append(
                            "Review unattached storage for "
                            "business or recovery requirements."
                        )

                    elif attached_instances and all(
                        item["instance_state"] == "stopped"
                        for item in attached_instances
                    ):

                        finding["financial_status"] = (
                            "STOPPED INSTANCE STORAGE"
                        )

                        finding["recommendations"].append(
                            "Review whether storage attached "
                            "to stopped instances is still needed."
                        )

                    elif any(
                        item["instance_state"] == "UNKNOWN"
                        for item in attached_instances
                    ):

                        finding["financial_status"] = (
                            "INSUFFICIENT DATA"
                        )

                    elif state != "in-use":

                        finding["financial_status"] = (
                            "REVIEW REQUIRED"
                        )

                    # Separate security investigation

                    if not volume["Encrypted"]:

                        finding["security_status"] = (
                            "UNENCRYPTED VOLUME"
                        )

                        finding["recommendations"].append(
                            "Review storage encryption "
                            "requirements and migration options."
                        )

                    findings.append(finding)

                    print("-" * 60)
                    print(f"Volume: {volume_id}")
                    print(f"Type: {volume['VolumeType']}")
                    print(f"Size: {volume['Size']} GiB")
                    print(f"State: {state}")
                    print(f"Age: {age_days} days")
                    print(f"Encrypted: {volume['Encrypted']}")

                    print(
                        f"Financial status: "
                        f"{finding['financial_status']}"
                    )

                    print(
                        f"Security status: "
                        f"{finding['security_status']}"
                    )

            if volume_count == 0:

                print("No EBS volumes found.")

            findings.append({
                "service": "Amazon EBS",
                "region": region,
                "volumes_discovered": volume_count,
                "status": "SCAN COMPLETE"
            })

        except (BotoCoreError, ClientError) as error:

            print(f"Scan failed in {region}: {error}")

            findings.append({
                "service": "Amazon EBS",
                "region": region,
                "status": "SCAN FAILED",
                "error": str(error)
            })

    print("\n" + "=" * 60)
    print("EBS INVESTIGATION FINDINGS")
    print("=" * 60)

    print(json.dumps(findings, indent=4))

    print("\nAutomatic remediation: DISABLED")
    print("Human approval: REQUIRED")
    print("Infrastructure changes: NONE")

    return findings


if __name__ == "__main__":

    detect_ebs_resources()