from evidence_validation import build_verified_findings
from financial_calculations import calculate_financial_metrics


def build_grounded_report(evidence, ai_analysis):

    validation = build_verified_findings(evidence)

    findings = validation["verified_findings"]

    resource_tools = {
        "monitor_ec2": "EC2",
        "detect_ebs_resources": "EBS",
        "detect_sagemaker_resources": "SageMaker Studio"
    }

    completed_scans = []
    unavailable_scans = []

    for tool, service in resource_tools.items():

        record = evidence.get(tool, {})

        if (
            record.get("status") == "EXECUTED"
            and isinstance(record.get("evidence"), list)
        ):

            completed_scans.append(service)

        else:

            unavailable_scans.append(service)

    lines = [
        "AWS FINANCIAL INVESTIGATION REPORT",
        "",
        "EXECUTIVE SUMMARY",
        "",
        f"Evidence-backed findings: {len(findings)}",
        "Operating mode: READ ONLY",
        "Human review: REQUIRED",
        "",
        "CONFIRMED FINDINGS",
        ""
    ]

    confirmed_categories = {
        "CONFIRMED BILLING",
        "CONFIRMED INVENTORY",
        "CONFIRMED API ACTIVITY",
        "ACCOUNT SPENDING CHANGE",
        "SECURITY CONCERN"
    }

    confirmed = [
        item for item in findings
        if item["classification"] in confirmed_categories
    ]

    for item in confirmed:

        lines.append(
            f"[{item['finding_id']}] "
            f"{item['classification']}: "
            f"{item['fact']}"
        )

    if not confirmed:

        lines.append(
            "No confirmed findings available."
        )

    lines.extend([
        "",
        "POTENTIAL ZOMBIE RESOURCES",
        ""
    ])

    potential = [
        item for item in findings
        if item["classification"] == "POTENTIAL WASTE"
    ]

    if completed_scans:

        lines.append(
            "Resource evidence collected: "
            + ", ".join(completed_scans)
        )

    if unavailable_scans:

        lines.append(
            "Resource evidence unavailable: "
            + ", ".join(unavailable_scans)
        )

    if potential:

        for item in potential:

            lines.append(
                f"[{item['finding_id']}] {item['fact']}"
            )

    elif not completed_scans:

        lines.append(
            "Unable to assess potential zombie resources. "
            "No successful resource scans are available."
        )

    else:

        lines.append(
            "No potential zombie signals identified "
            "in the available resource evidence."
        )

    if unavailable_scans:

        lines.append(
            "Resource assessment is incomplete. "
            "Unexamined resources cannot be classified."
        )

    lines.append(
        "Available resource evidence does not establish "
        "that all resources are necessary or healthy."
    )

    lines.extend([
        "",
        "ADDITIONAL REVIEW CANDIDATES",
        ""
    ])

    review_candidates = [
        item for item in findings
        if item["classification"] in {
            "REVIEW REQUIRED",
            "INSUFFICIENT EVIDENCE"
        }
    ]

    if review_candidates:

        for item in review_candidates:

            lines.append(
                f"[{item['finding_id']}] {item['fact']}"
            )

    else:

        lines.append(
            "No additional review candidates identified "
            "in the available evidence."
        )

    lines.extend([
        "",
        "FINANCIAL IMPACT",
        ""
    ])

    billing = evidence.get("get_aws_costs", {})

    try:

        if billing.get("status") != "EXECUTED":

            raise ValueError(
                "Successful billing evidence unavailable."
            )

        metrics = calculate_financial_metrics(
            billing["evidence"]
        )

        lines.extend([
            f"Reported cost: "
            f"${metrics['total_reported_cost_usd']}",

            f"Average daily cost: "
            f"${metrics['average_daily_cost_usd']}",

            f"Projected 30-day cost: "
            f"${metrics['projected_30_day_cost_usd']}",

            f"Annualized cost: "
            f"${metrics['annualized_cost_usd']}",

            f"Estimated billing days: "
            f"{metrics['estimated_billing_days']} "
            f"of {metrics['billing_days']}",

            "",
            "Projections are estimates, not guaranteed "
            "future costs or savings.",
            "",
            "SERVICE COST BREAKDOWN",
            ""
        ])

        for service, values in metrics[
            "service_metrics"
        ].items():

            lines.append(
                f"{service}: "
                f"${values['reported_cost_usd']} reported; "
                f"${values['projected_30_day_cost_usd']} "
                "projected over 30 days."
            )

    except Exception as error:

        lines.append(
            f"Financial calculations unavailable: {error}"
        )

    # DETERMINISTIC RECOMMENDATIONS

    lines.extend([
        "",
        "RECOMMENDED ACTIONS",
        ""
    ])

    recommendations = []

    if unavailable_scans:

        recommendations.append(
            "Collect missing resource evidence for: "
            + ", ".join(unavailable_scans)
            + "."
        )

    if billing.get("status") != "EXECUTED":

        recommendations.append(
            "Obtain successful billing evidence before "
            "making financial conclusions."
        )

    for item in findings:

        classification = item["classification"]
        finding_id = item["finding_id"]

        if classification == "POTENTIAL WASTE":

            recommendations.append(
                f"[{finding_id}] Verify business necessity "
                "and resource dependencies before "
                "considering corrective action."
            )

        elif classification == "REVIEW REQUIRED":

            recommendations.append(
                f"[{finding_id}] Review resource ownership, "
                "operational requirements and associated costs."
            )

        elif classification == "INSUFFICIENT EVIDENCE":

            recommendations.append(
                f"[{finding_id}] Collect additional "
                "utilization evidence before classification."
            )

        elif classification == "SECURITY CONCERN":

            recommendations.append(
                f"[{finding_id}] Review encryption "
                "requirements against applicable security "
                "policies."
            )

    if billing.get("status") == "EXECUTED":

        recommendations.append(
            "Review billing trends and verify estimated "
            "charges after billing data is updated."
        )

    if not recommendations:

        recommendations.append(
            "Collect sufficient evidence before "
            "recommending corrective action."
        )

    for recommendation in recommendations:

        lines.append(f"- {recommendation}")

    # SEPARATE UNVERIFIED AI ANALYSIS

    ai_analysis_available = (
        isinstance(ai_analysis, str)
        and bool(ai_analysis.strip())
    )

    lines.extend([
        "",
        "AI-GENERATED ANALYSIS - NOT FACTUALLY VERIFIED",
        ""
    ])

    if ai_analysis_available:

        lines.extend([
            "AI analysis is excluded from this grounded report.",
            "Review the separate llm_draft field in the "
            "agent investigation record.",
            "AI conclusions must be checked against "
            "source evidence before acceptance."
        ])

    else:

        lines.append(
            "No AI analysis available."
        )

    lines.extend([
        "",
        "EVIDENCE LIMITATIONS",
        ""
    ])

    for limitation in validation["limitations"]:

        lines.append(f"- {limitation}")

    lines.extend([
        "",
        "HUMAN APPROVAL REQUIREMENTS",
        "",
        "All corrective actions require human approval.",
        "Review resource dependencies before remediation.",
        "Verify AI recommendations against source evidence.",
        "Automatic remediation: DISABLED.",
        "",
        "EVIDENCE TRACEABILITY",
        ""
    ])

    for item in findings:

        lines.append(
            f"[{item['finding_id']}] "
            f"{item['source_tool']} -> "
            f"{item['evidence_path']}"
        )

    return {
        "report": "\n".join(lines),
        "evidence_validation": validation,
        "report_engine": "Deterministic Python + LLM analysis",
        "resource_scan_coverage": {
            "successful_tools": completed_scans,
            "unavailable_tools": unavailable_scans
        },
        "ai_analysis_available": ai_analysis_available,
        "ai_analysis_embedded": False,
        "factual_accuracy_verified": False,
        "automatic_remediation": False,
        "human_review_required": True
    }