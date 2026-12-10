
from cost_explorer import get_aws_costs
from cloudwatch_monitor import monitor_ec2
from cloudtrail_monitor import monitor_cloudtrail
from sagemaker_detector import detect_sagemaker_resources
from ebs_detector import detect_ebs_resources
from financial_calculations import calculate_financial_metrics


def get_verified_aws_costs():

    billing = get_aws_costs()

    try:
        calculations = calculate_financial_metrics(billing)

        return {
            **billing,
            "financial_calculations": calculations
        }

    except Exception as error:

        return {
            **billing,
            "financial_calculations": {
                "status": "FAILED",
                "error": str(error)
            }
        }


TOOL_REGISTRY = {
    "get_aws_costs": get_verified_aws_costs,
    "monitor_ec2": monitor_ec2,
    "monitor_cloudtrail": monitor_cloudtrail,
    "detect_sagemaker_resources": detect_sagemaker_resources,
    "detect_ebs_resources": detect_ebs_resources
}


TOOL_DESCRIPTIONS = {
    "get_aws_costs": (
        "Retrieve AWS billing evidence and deterministic "
        "Python financial calculations. Use the calculated "
        "totals, percentages and projections instead of "
        "performing independent arithmetic. Projections "
        "are estimates, not guaranteed future costs."
    ),

    "monitor_ec2": (
        "Investigate EC2 instance utilization, stopped "
        "instances and potential idle compute."
    ),

    "monitor_cloudtrail": (
        "Investigate recent AWS management API activity. "
        "Activity counts do not establish billable usage."
    ),

    "detect_sagemaker_resources": (
        "Inspect SageMaker Studio domains, spaces, "
        "storage configuration and associated applications."
    ),

    "detect_ebs_resources": (
        "Inspect EBS volumes, unattached storage, "
        "stopped instance storage and encryption status."
    )
}


TOOL_CONFIG = {
    "tools": [
        {
            "toolSpec": {
                "name": name,
                "description": description,
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {},
                        "additionalProperties": False
                    }
                }
            }
        }
        for name, description in TOOL_DESCRIPTIONS.items()
    ]
}


def contains_failure(data):

    if isinstance(data, dict):

        if data.get("status") in [
            "SCAN FAILED", "FAILED", "DENIED"
        ]:
            return True

        return any(
            contains_failure(value)
            for value in data.values()
        )

    if isinstance(data, list):

        return any(
            contains_failure(item)
            for item in data
        )

    return False


def execute_tool(tool_name, tool_input=None):

    if tool_name not in TOOL_REGISTRY:
        return {
            "status": "DENIED",
            "error": "Tool is not authorized."
        }

    if tool_input is not None and tool_input != {}:
        return {
            "status": "DENIED",
            "error": "Unexpected tool parameters."
        }

    print(f"\nAGENT TOOL REQUEST: {tool_name}")

    try:

        result = TOOL_REGISTRY[tool_name]()

        if result is None:
            return {
                "status": "FAILED",
                "error": "Tool returned no evidence."
            }

        if contains_failure(result):
            return {
                "status": "FAILED",
                "tool": tool_name,
                "error": "Incomplete or failed evidence detected.",
                "evidence": result
            }

        return {
            "status": "EXECUTED",
            "tool": tool_name,
            "evidence": result
        }

    except Exception as error:

        return {
            "status": "FAILED",
            "tool": tool_name,
            "error": str(error)
        }


if __name__ == "__main__":

    print("=" * 60)
    print("AWS FINANCIAL AGENT - TOOL REGISTRY")
    print("=" * 60)

    for name in TOOL_REGISTRY:
        print(f"REGISTERED: {name}")

    print(f"\nTotal registered tools: {len(TOOL_REGISTRY)}")

    print("\nFINANCIAL CALCULATION INTEGRATION")

    assert TOOL_REGISTRY["get_aws_costs"] is get_verified_aws_costs

    print("Calculation engine connected: PASS")

    print("\nUNAUTHORIZED TOOL TEST")

    result = execute_tool("delete_ec2_instance")

    assert result["status"] == "DENIED"

    print(result)

    print("\nUNEXPECTED PARAMETER TEST")

    result = execute_tool(
        "get_aws_costs",
        {"unauthorized_parameter": True}
    )

    assert result["status"] == "DENIED"

    print(result)

    print("\nNESTED FAILURE DETECTION TEST")

    assert contains_failure({
        "financial_calculations": {
            "status": "FAILED"
        }
    })

    print("Nested failure detection: PASS")

    print("\nRegistry inspection complete.")
    print("No AWS collectors executed.")
