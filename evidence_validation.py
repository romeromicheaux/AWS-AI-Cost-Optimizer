from financial_calculations import calculate_financial_metrics


def build_verified_findings(evidence):

    findings = []
    limitations = []

    def add_finding(tool, path, classification, fact):

        findings.append({
            "finding_id": f"F{len(findings) + 1:03d}",
            "source_tool": tool,
            "evidence_path": path,
            "classification": classification,
            "fact": fact
        })

    def get_evidence(tool):

        record = evidence.get(tool, {})

        if record.get("status") != "EXECUTED":
            limitations.append(
                f"{tool}: Successful evidence unavailable."
            )
            return None

        return record.get("evidence")

    # BILLING EVIDENCE

    tool = "get_aws_costs"
    billing = get_evidence(tool)

    if billing is not None:

        try:
            metrics = calculate_financial_metrics(billing)

            add_finding(
                tool,
                "total_reported_cost",
                "CONFIRMED BILLING",
                f"Reported spending: "
                f"${metrics['total_reported_cost_usd']} "
                f"over {metrics['billing_days']} days."
            )

            add_finding(
                tool,
                "daily_costs",
                "BILLING LIMITATION",
                f"{metrics['estimated_billing_days']} "
                "billing days are estimated."
            )

            for service, amount in metrics[
                "service_metrics"
            ].items():

                add_finding(
                    tool,
                    f"service_totals.{service}",
                    "CONFIRMED BILLING",
                    f"{service}: "
                    f"${amount['reported_cost_usd']}."
                )

            for change in metrics["daily_changes"]:

                percentage = change["percentage_change"]

                percentage_display = (
                    f"{percentage}%"
                    if percentage is not None
                    else "Not calculable"
                )

                add_finding(
                    tool,
                    "daily_costs",
                    "ACCOUNT SPENDING CHANGE",
                    f"Total account spending changed "
                    f"from {change['previous_date']} "
                    f"to {change['current_date']} "
                    f"by ${change['cost_change_usd']}. "
                    f"Percentage change: "
                    f"{percentage_display}."
                )

        except Exception as error:

            limitations.append(
                f"Billing validation failed: {error}"
            )

    # EC2 EVIDENCE

    tool = "monitor_ec2"
    instances = get_evidence(tool)

    if instances is not None:

        for index, instance in enumerate(instances):

            instance_id = instance.get("instance_id")

            if not instance_id:
                continue

            status = instance.get("status")

            if status == "STOPPED INSTANCE":

                add_finding(
                    tool,
                    f"[{index}]",
                    "REVIEW REQUIRED",
                    f"{instance_id} is stopped. "
                    "Waste has not been established."
                )

            elif status == "INSUFFICIENT DATA":

                add_finding(
                    tool,
                    f"[{index}]",
                    "INSUFFICIENT EVIDENCE",
                    f"{instance_id} has insufficient "
                    "utilization data."
                )

            elif status == "POTENTIAL ZOMBIE":

                add_finding(
                    tool,
                    f"[{index}]",
                    "POTENTIAL WASTE",
                    f"{instance_id} has a potential "
                    "idle resource signal. "
                    "Business necessity is unknown."
                )

    # EBS EVIDENCE

    tool = "detect_ebs_resources"
    volumes = get_evidence(tool)

    if volumes is not None:

        for index, volume in enumerate(volumes):

            volume_id = volume.get("volume_id")

            if not volume_id:
                continue

            if volume.get("encrypted") is False:

                add_finding(
                    tool,
                    f"[{index}].encrypted",
                    "SECURITY CONCERN",
                    f"{volume_id} is unencrypted. "
                    "A compliance violation has "
                    "not been established."
                )

            status = volume.get("financial_status")

            if status == "STOPPED INSTANCE STORAGE":

                add_finding(
                    tool,
                    f"[{index}]",
                    "REVIEW REQUIRED",
                    f"{volume_id} is attached to "
                    "a stopped instance. "
                    "Storage necessity is unknown."
                )

            elif status == "POTENTIAL ZOMBIE":

                add_finding(
                    tool,
                    f"[{index}]",
                    "POTENTIAL WASTE",
                    f"{volume_id} has an unattached "
                    "storage signal. "
                    "Deletion is not authorized."
                )

    # SAGEMAKER EVIDENCE

    tool = "detect_sagemaker_resources"
    resources = get_evidence(tool)

    if resources is not None:

        for index, resource in enumerate(resources):

            if (
                resource.get("status")
                == "DOMAIN INVENTORY COMPLETE"
            ):

                add_finding(
                    tool,
                    f"[{index}]",
                    "CONFIRMED INVENTORY",
                    f"Domain {resource.get('domain_id')} "
                    f"contains "
                    f"{resource.get('spaces_discovered')} "
                    "discovered spaces. "
                    "Domain-specific costs are unverified."
                )

            elif resource.get("status") == "POTENTIAL ZOMBIE":

                add_finding(
                    tool,
                    f"[{index}]",
                    "POTENTIAL WASTE",
                    f"Studio space "
                    f"{resource.get('space_name', 'unknown')} "
                    "requires further review."
                )

    # CLOUDTRAIL EVIDENCE

    tool = "monitor_cloudtrail"
    activity = get_evidence(tool)

    if activity is not None:

        for index, region in enumerate(activity):

            if region.get("status") == "SCAN COMPLETE":

                add_finding(
                    tool,
                    f"[{index}].total_events",
                    "CONFIRMED API ACTIVITY",
                    f"{region.get('region')}: "
                    f"{region.get('total_events')} "
                    "management events. "
                    "Billable usage is not established."
                )

    # GLOBAL EVIDENCE LIMITATIONS

    limitations.extend([
        "Resource-level billing allocation is unavailable.",
        "Business necessity has not been established.",
        "Security compliance policies were not supplied.",
        "Financial projections are not guaranteed savings.",
        "Free-text LLM conclusions require human review."
    ])

    return {
        "validation_engine": "Deterministic Python",
        "findings_count": len(findings),
        "verified_findings": findings,
        "limitations": limitations,
        "factual_accuracy_verified": False,
        "automatic_remediation": False,
        "human_review_required": True
    }