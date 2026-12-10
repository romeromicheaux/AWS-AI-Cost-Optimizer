import re


REQUIRED_SECTIONS = [
    "EXECUTIVE SUMMARY",
    "CONFIRMED FINDINGS",
    "POTENTIAL ZOMBIE RESOURCES",
    "FINANCIAL IMPACT",
    "RECOMMENDED ACTIONS",
    "EVIDENCE LIMITATIONS",
    "HUMAN APPROVAL REQUIREMENTS"
]


def find_failed_scans(data):

    failures = []

    if isinstance(data, dict):

        if data.get("status") in [
            "SCAN FAILED",
            "FAILED",
            "DENIED"
        ]:
            failures.append(data)

        for value in data.values():
            failures.extend(find_failed_scans(value))

    elif isinstance(data, list):

        for item in data:
            failures.extend(find_failed_scans(item))

    return failures


def validate_agent_result(
    result,
    max_tool_calls=5
):

    issues = []

    report = result.get("report", "")
    evidence = result.get("evidence", {})
    execution_log = result.get("execution_log", [])

    if not evidence:
        issues.append("No investigation evidence collected.")

    successful_tools = [
        item for item in evidence.values()
        if item.get("status") == "EXECUTED"
        and not find_failed_scans(item)
    ]

    if not successful_tools:
        issues.append("No fully successful tool results.")

    if result.get("stop_reason") != "end_turn":
        issues.append("Agent did not finish normally.")

    if not report.strip():
        issues.append("Investigation report is empty.")

    headings = set()

    for line in report.splitlines():

        heading = re.sub(
            r"^[\s#*\d.)-]+",
            "",
            line
        )

        heading = heading.strip(" *:#").upper()

        headings.add(heading)

    missing_sections = [
        section for section in REQUIRED_SECTIONS
        if section not in headings
    ]

    if missing_sections:
        issues.append(
            "Missing report sections: "
            + ", ".join(missing_sections)
        )

    failed_scans = find_failed_scans(evidence)

    if failed_scans:
        issues.append(
            f"{len(failed_scans)} failed or denied "
            "evidence records detected."
        )

    denied_requests = [
        entry for entry in execution_log
        if entry.get("status") == "DENIED"
    ]

    if denied_requests:
        issues.append("Denied tool requests detected.")

    if result.get("tool_calls", 0) > max_tool_calls:
        issues.append("Tool execution limit exceeded.")

    if result.get("automatic_remediation") is not False:
        issues.append("Remediation safety flag is invalid.")

    if result.get("human_approval_required") is not True:
        issues.append("Human approval requirement is missing.")

    validation = {
        "status": (
            "REVIEW REQUIRED"
            if issues
            else "VALIDATION PASSED"
        ),
        "issues": issues,
        "missing_sections": missing_sections,
        "failed_scan_count": len(failed_scans),
        "successful_tools": len(successful_tools),
        "human_review_required": True,
        "factual_accuracy_verified": False
    }

    return validation


if __name__ == "__main__":

    print("=" * 60)
    print("AGENT VALIDATION - LOCAL TEST")
    print("=" * 60)

    valid_result = {
        "report": "\n\n".join(
            section + "\nSimulated test content."
            for section in REQUIRED_SECTIONS
        ),
        "evidence": {
            "get_aws_costs": {
                "status": "EXECUTED",
                "evidence": {
                    "status": "SCAN COMPLETE"
                }
            }
        },
        "execution_log": [],
        "stop_reason": "end_turn",
        "tool_calls": 1,
        "automatic_remediation": False,
        "human_approval_required": True
    }

    invalid_result = {
        "report": "Incomplete investigation.",
        "evidence": {},
        "execution_log": [],
        "stop_reason": "max_tokens",
        "tool_calls": 0,
        "automatic_remediation": False,
        "human_approval_required": True
    }

    valid_test = validate_agent_result(valid_result)
    invalid_test = validate_agent_result(invalid_result)

    assert valid_test["status"] == "VALIDATION PASSED"
    assert invalid_test["status"] == "REVIEW REQUIRED"

    print("\nValid report test:")
    print(valid_test)

    print("\nIncomplete report test:")
    print(invalid_test)

    print("\nALL VALIDATION TESTS PASSED")
    print("Data source: Simulation")
    print("AWS API calls: NONE")