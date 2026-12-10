# AWS AI Cost Optimizer

## Agentic Financial Investigation System

An evidence-driven agentic AI solution designed to investigate AWS spending, identify potentially unnecessary cloud resources, and detect storage security concerns.

The system combines Amazon Bedrock, Claude Sonnet 4.6, Python, and live AWS APIs to perform controlled financial investigations.

## Project Objectives

- Investigate unexpected AWS spending.
- Identify potential zombie resources.
- Evaluate EC2 utilization.
- Detect unnecessary storage and unused SageMaker Studio resources.
- Identify storage encryption concerns.
- Produce traceable, evidence-backed financial reports.
- Prevent unsupported AI conclusions from entering official reports.

## Technology Stack

- Python
- Boto3 — AWS SDK
- Amazon Bedrock
- Claude Sonnet 4.6
- AWS Cost Explorer
- Amazon EC2
- Amazon CloudWatch
- AWS CloudTrail
- Amazon SageMaker
- Amazon EBS
- AWS IAM
- AWS STS
- Python Decimal
- JSON
- Python unittest

## Agentic Architecture

Unlike a traditional fixed automation workflow, the system allows the LLM to select authorized investigation tools, receive evidence, and determine whether additional investigation is necessary.

Python controls tool execution, financial calculations, evidence classification, report generation, and safety enforcement.

## Security and Guardrails

- Read-only AWS permissions
- AWS account identity verification
- Explicit human authorization
- Authorized tool allowlist
- Duplicate tool execution prevention
- Maximum five tool executions
- Maximum eight reasoning iterations
- Deterministic financial calculations
- Evidence traceability
- Separate unverified LLM analysis
- Mandatory human review
- Automatic remediation disabled

## Testing and Validation

| Test Category | Passed |
|---|---:|
| Financial calculations | 7 |
| Evidence validation | 14 |
| Agent integration and resilience | 10 |
| **Total** | **31** |

Live AWS investigation results:

- Five successful investigation tools
- Twenty-five evidence-backed findings
- Zero failed scans
- Reconciled billing totals
- Successful grounded report generation
- No automated infrastructure changes

## Evidence-Based Reporting

The system separates confirmed evidence from AI-generated interpretations.

Financial calculations are performed using Python Decimal rather than relying on LLM arithmetic.

Each classified finding receives a unique identifier and a reference to its underlying evidence.

Unsupported AI conclusions remain in a separate draft requiring human review.

## Current Limitations

- Resource investigations cover two AWS regions.
- Resource-level billing attribution is limited.
- EC2 utilization assessments depend on available metrics.
- Financial projections are estimates, not guaranteed savings.
- The final live run used an unintended objective; default-objective verification remains outstanding.
- Production readiness has not been established.

## Project Status

Version 1.0 — Functional proof of concept.

Core development, regression testing, and live AWS integration completed.

## Engineering Philosophy

AI can investigate and recommend. Evidence must support the conclusion. Humans retain control over infrastructure changes.

## Author

Romero Micheaux

Agentic AI Engineering | AWS Cloud Engineering | AI Operations | Enterprise IT