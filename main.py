import json
from datetime import datetime, timezone
from pathlib import Path

from financial_agent import run_financial_agent


PROJECT_NAME = "AWS AI Cost Optimizer"
VERSION = "1.0"

REPORT_DIRECTORY = Path(__file__).resolve().parent / "reports"

DEFAULT_OBJECTIVE = (
    "Investigate AWS spending and identify potential "
    "zombie resources, unnecessary costs and relevant "
    "storage security concerns using available evidence."
)


def save_report(report, filename):

    REPORT_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    report_path = REPORT_DIRECTORY / filename

    with open(report_path, "w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4,
            default=str
        )

    print(f"\nReport saved: {report_path}")

    return report_path


def main():

    print("=" * 60)
    print("AWS AI COST OPTIMIZER")
    print("AGENTIC FINANCIAL INVESTIGATION")
    print(f"Version: {VERSION}")
    print("=" * 60)

    print("Operating mode: READ ONLY")
    print("Automatic remediation: DISABLED")
    print("Human approval: REQUIRED")

    print("\nDEFAULT INVESTIGATION OBJECTIVE")
    print("-" * 60)
    print(DEFAULT_OBJECTIVE)

    objective = input(
        "\nEnter an investigation objective "
        "or press Enter to use the default: "
    ).strip()

    if not objective:
        objective = DEFAULT_OBJECTIVE

    print("\nINVESTIGATION OBJECTIVE")
    print("-" * 60)
    print(objective)

    print("\nThis investigation may invoke Amazon Bedrock")
    print("and authorized AWS read-only APIs.")
    print("AWS usage charges may apply.")

    approval = input(
        "\nAuthorize agent investigation? (yes/no): "
    ).strip().lower()

    if approval != "yes":

        print("\nInvestigation cancelled.")
        print("Agent execution: NOT STARTED")

        return

    timestamp = datetime.now(timezone.utc)

    report_id = timestamp.strftime(
        "%Y%m%d_%H%M%S"
    )

    try:

        agent_result = run_financial_agent(objective)

    except Exception as error:

        agent_result = {
            "status": "FAILED",
            "error": str(error),
            "evidence": {},
            "execution_log": [],
            "automatic_remediation": False,
            "human_approval_required": True
        }

        print(f"\nAgent failed: {error}")

    evidence_report = {
        "project": PROJECT_NAME,
        "version": VERSION,
        "investigation_id": report_id,
        "timestamp_utc": timestamp.isoformat(),
        "objective": objective,
        "evidence": agent_result.get("evidence", {}),
        "execution_log": agent_result.get(
            "execution_log", []
        )
    }

    final_report = {
        "project": PROJECT_NAME,
        "version": VERSION,
        "investigation_id": report_id,
        "timestamp_utc": timestamp.isoformat(),
        "architecture": "Agent-driven investigation",
        "human_execution_approved": True,
        "agent_result": agent_result,
        "automatic_remediation": False,
        "human_review_required": True
    }

    save_report(
        evidence_report,
        f"agent_evidence_{report_id}.json"
    )

    save_report(
        final_report,
        f"agent_investigation_{report_id}.json"
    )

    print("\n" + "=" * 60)
    print("FINAL INVESTIGATION SUMMARY")
    print("=" * 60)

    print(f"Investigation ID: {report_id}")

    print(
        f"Agent status: "
        f"{agent_result.get('status', 'UNKNOWN')}"
    )

    print(
        f"Tool calls: "
        f"{agent_result.get('tool_calls', 0)}"
    )

    print(
        f"Input tokens: "
        f"{agent_result.get('input_tokens', 0)}"
    )

    print(
        f"Output tokens: "
        f"{agent_result.get('output_tokens', 0)}"
    )

    print("Evidence and investigation reports saved.")
    print("Automatic remediation: DISABLED")
    print("Human review: REQUIRED")
    print("=" * 60)


if __name__ == "__main__":
    main()