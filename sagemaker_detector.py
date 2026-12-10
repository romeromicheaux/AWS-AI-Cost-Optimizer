import boto3
import json
from botocore.exceptions import BotoCoreError, ClientError


AWS_PROFILE = "zombie-detector"
REGIONS = ["us-east-1", "us-east-2"]


def detect_sagemaker_resources():

    findings = []

    session = boto3.Session(profile_name=AWS_PROFILE)

    print("=" * 60)
    print("SAGEMAKER - ZOMBIE RESOURCE DETECTOR")
    print("=" * 60)

    for region in REGIONS:

        print(f"\nScanning region: {region}")

        domain_count = 0
        space_count = 0
        zombie_count = 0

        try:

            client = session.client(
                "sagemaker",
                region_name=region
            )

            paginator = client.get_paginator("list_domains")

            for page in paginator.paginate():

                for domain in page["Domains"]:

                    domain_count += 1

                    domain_id = domain["DomainId"]
                    domain_name = domain["DomainName"]

                    print(f"\nDomain: {domain_name}")
                    print(f"Status: {domain['Status']}")

                    domain_space_count = 0

                    space_paginator = client.get_paginator(
                        "list_spaces"
                    )

                    for space_page in space_paginator.paginate(
                        DomainIdEquals=domain_id
                    ):

                        for space in space_page["Spaces"]:

                            space_count += 1
                            domain_space_count += 1

                            space_name = space["SpaceName"]

                            details = client.describe_space(
                                DomainId=domain_id,
                                SpaceName=space_name
                            )

                            storage = (
                                details.get("SpaceSettings", {})
                                .get("SpaceStorageSettings", {})
                                .get("EbsStorageSettings", {})
                                .get("EbsVolumeSizeInGb")
                            )

                            apps = []

                            app_paginator = client.get_paginator(
                                "list_apps"
                            )

                            for app_page in app_paginator.paginate(
                                DomainIdEquals=domain_id,
                                SpaceNameEquals=space_name
                            ):

                                apps.extend(app_page["Apps"])

                            active_apps = [
                                app for app in apps
                                if app["Status"] not in [
                                    "Deleted",
                                    "Failed"
                                ]
                            ]

                            finding = {
                                "service": "Amazon SageMaker",
                                "region": region,
                                "domain_id": domain_id,
                                "space_name": space_name,
                                "storage_gb": storage,
                                "active_apps": len(active_apps)
                            }

                            print(f"\nSpace: {space_name}")
                            print(f"Storage GB: {storage}")
                            print(f"Active apps: {len(active_apps)}")

                            if not active_apps:

                                zombie_count += 1

                                finding["status"] = (
                                    "POTENTIAL ZOMBIE"
                                )

                                finding["recommendation"] = (
                                    "Review persistent storage, "
                                    "business requirements and "
                                    "associated billing."
                                )

                            else:

                                finding["status"] = (
                                    "APPLICATION ACTIVITY FOUND"
                                )

                            findings.append(finding)

                            print(f"Status: {finding['status']}")

                    findings.append({
                        "service": "Amazon SageMaker",
                        "region": region,
                        "domain_id": domain_id,
                        "domain_name": domain_name,
                        "domain_status": domain["Status"],
                        "spaces_discovered": domain_space_count,
                        "status": "DOMAIN INVENTORY COMPLETE"
                    })

                    if domain_space_count == 0:
                        print("No Studio spaces found.")

            if domain_count == 0:
                print("No SageMaker domains found.")

            findings.append({
                "service": "Amazon SageMaker",
                "region": region,
                "scan_scope": "Studio domains and spaces",
                "domains_discovered": domain_count,
                "spaces_discovered": space_count,
                "potential_zombies": zombie_count,
                "status": "SCAN COMPLETE"
            })

        except (BotoCoreError, ClientError) as error:

            print(f"Scan failed in {region}: {error}")

            findings.append({
                "service": "Amazon SageMaker",
                "region": region,
                "status": "SCAN FAILED",
                "error": str(error)
            })

    print("\n" + "=" * 60)
    print("SAGEMAKER INVESTIGATION FINDINGS")
    print("=" * 60)

    print(json.dumps(findings, indent=4))

    print("\nAutomatic remediation: DISABLED")
    print("Human approval: REQUIRED")
    print("Infrastructure changes: NONE")

    return findings


if __name__ == "__main__":
    detect_sagemaker_resources()