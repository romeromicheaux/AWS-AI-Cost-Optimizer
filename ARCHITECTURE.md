# AWS AI Cost Optimizer — System Architecture

## 1. Architecture Overview

The system uses an agent-driven architecture combining LLM reasoning, authorized AWS tools, deterministic Python calculations, evidence validation, and human oversight.

## 2. Application Layers

| Layer | File | Responsibility |
|---|---|---|
| Application interface | main.py | Investigation objective and human authorization |
| Agent orchestration | financial_agent.py | Reasoning loop and tool execution |
| Tool authorization | agent_tools.py | Authorized tool registry |
| Financial calculations | financial_calculations.py | Deterministic financial mathematics |
| Evidence validation | evidence_validation.py | Evidence classification and traceability |
| Report generation | grounded_report.py | Evidence-backed reporting |
| Execution validation | agent_validation.py | Investigation integrity checks |

## 3. AWS Resources and Integration

| AWS Service | Integration File | Function |
|---|---|---|
| Amazon Bedrock | financial_agent.py | Claude Sonnet 4.6 inference |
| AWS Cost Explorer | cost_explorer.py | Live financial data |
| Amazon EC2 | cloudwatch_monitor.py | Instance inventory |
| Amazon CloudWatch | cloudwatch_monitor.py | Resource utilization |
| Amazon SageMaker | sagemaker_detector.py | Studio domain and space investigation |
| Amazon EBS | ebs_detector.py | Storage and encryption investigation |
| AWS CloudTrail | cloudtrail_monitor.py | Management API activity |
| AWS STS | financial_agent.py | Account identity verification |
| AWS IAM | AWS-side policies | Read-only access enforcement |

## 4. Investigation Data Flow

1. Human operator provides an investigation objective.
2. Human operator authorizes execution.
3. AWS account identity is verified.
4. Claude selects authorized investigation tools.
5. Python validates and executes tool requests.
6. AWS evidence is returned to Claude.
7. Claude evaluates evidence and determines whether additional investigation is necessary.
8. Python performs deterministic financial calculations and evidence classification.
9. The grounded report is generated.
10. Execution and report structure are validated.
11. Evidence and investigation records are saved.
12. Human review is required before corrective action.

## 5. Agent Execution Controls

- Maximum five tool executions.
- Maximum eight reasoning iterations.
- Authorized tool allowlist.
- Duplicate execution prevention.
- Unexpected parameter rejection.
- AWS account verification.
- Read-only IAM permissions.
- Automatic remediation disabled.

## 6. Evidence and Hallucination Controls

The architecture separates LLM reasoning from official evidence-backed reporting.

Python Decimal performs financial calculations.

Deterministic rules classify resource findings and assign unique evidence identifiers.

The grounded report excludes unrestricted LLM narrative.

The original AI analysis is preserved separately for human review.

Passing structural validation does not establish universal factual accuracy.

## 7. Failure Handling

The system detects and handles:

- Incorrect AWS account.
- Unauthorized tool requests.
- Invalid tool parameters.
- Duplicate tool requests.
- Failed evidence collection.
- Bedrock connection failures.
- Incomplete model responses.
- Tool execution limit violations.
- Iteration limit violations.

Failed investigations require additional review.

## 8. Testing Architecture

| Test File | Passed Tests |
|---|---:|
| test_financial_calculations.py | 7 |
| test_evidence_validation.py | 14 |
| test_agent_integration.py | 10 |
| Total | 31 |

## 9. Data Storage

Investigation evidence and reports are stored locally in JSON format.

Private reports, credentials, development backups, and generated Python cache files are excluded from public version control.

## 10. Architectural Limitations

- Resource scans cover Northern Virginia and Ohio.
- Resource-level billing attribution is unavailable.
- Business necessity requires human verification.
- Financial projections are not guaranteed savings.
- Execution limits are not hard financial spending limits.
- Production deployment and production readiness have not been established.

## 11. Design Principle

The LLM reasons.

Python enforces controls.

AWS supplies evidence.

Humans retain authority.

---

Author: Romero Micheaux

Version: 1.0

December 2026