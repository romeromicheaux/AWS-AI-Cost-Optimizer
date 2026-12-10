# AWS AI Cost Optimizer — Engineering Log

Version: 1.0

Author: Romero Micheaux

## 1. Fixed Workflow vs. Agentic Architecture

**Problem:** The original application executed a predetermined sequence of AWS collectors before sending evidence to the LLM.

**Cause:** Python controlled the investigation sequence rather than allowing the model to select tools.

**Correction:** Implemented an iterative agent orchestration loop using Amazon Bedrock tool calling.

**Verification:** Live execution demonstrated tool selection across multiple reasoning iterations.

**Status:** Passed.

## 2. Unsupported Financial Calculations

**Problem:** LLM-generated financial statements contained inaccurate calculations and misleading spending comparisons.

**Cause:** Financial arithmetic was delegated to the language model.

**Correction:** Implemented deterministic calculations using Python Decimal, billing reconciliation, and explicit projection methods.

**Verification:** Seven financial calculation tests passed.

**Status:** Passed.

## 3. Incorrect Financial Attribution

**Problem:** The LLM attributed an 815.05% account-level spending increase to an individual service.

**Cause:** Account-level and service-level financial evidence were incorrectly associated.

**Correction:** Introduced deterministic evidence classification with explicit account-level spending labels.

**Verification:** Evidence regression tests and the final live report confirmed correct attribution.

**Status:** Passed.

## 4. Unsupported Resource Conclusions

**Problem:** AI analysis suggested resource waste and infrastructure costs without sufficient supporting evidence.

**Cause:** The LLM inferred operational necessity and resource-level billing from incomplete information.

**Correction:** Separated confirmed inventory, potential waste, insufficient evidence, and review candidates.

**Verification:** The grounded report correctly distinguished stopped instances, insufficient utilization data, and unverified SageMaker domain costs.

**Status:** Passed.

## 5. Security Classification

**Problem:** An unencrypted EBS volume was described as a compliance violation.

**Cause:** The model inferred compliance requirements without an applicable security policy.

**Correction:** Classified unencrypted storage as a security concern rather than a confirmed compliance violation.

**Verification:** Evidence tests and live reporting confirmed the corrected classification.

**Status:** Passed.

## 6. Missing Investigation Evidence

**Problem:** Empty resource results could be interpreted as confirmation that no resources required investigation.

**Cause:** Missing evidence and successful empty inventories were not adequately distinguished.

**Correction:** Added regional inventory summaries for SageMaker and EBS, failed-scan detection, and explicit report limitations.

**Verification:** Missing and failed evidence regression tests passed.

**Remaining limitation:** EC2 does not yet provide explicit regional summaries for every successful empty inventory.

**Status:** Improved with documented limitation.

## 7. Unrestricted AI Narrative

**Problem:** Unsupported LLM conclusions could enter the official financial investigation report.

**Cause:** Generated narrative was treated as the primary report.

**Correction:** Implemented deterministic grounded reporting and retained the original LLM analysis in a separate draft.

**Verification:** Unsupported narrative exclusion test and final live investigation passed.

**Status:** Passed.

## 8. Agent Execution Safety

**Problem:** Agent-driven tool selection requires protection against unauthorized requests, repeated execution, and excessive iterations.

**Correction:**

- Read-only IAM permissions.
- AWS account verification.
- Authorized tool registry.
- Duplicate tool prevention.
- Parameter validation.
- Tool execution limits.
- Reasoning iteration limits.
- Human authorization.

**Verification:** Ten integration and resilience tests passed.

**Status:** Passed.

## 9. Real-World Financial Discovery

Live billing analysis revealed recurring SageMaker charges despite the absence of expected active workloads.

Manual investigation identified an unused SageMaker Studio space.

The space was manually removed following human review.

Subsequent estimated billing showed a substantial decline, followed by a day with no reported SageMaker charge.

Finalized billing is required to confirm sustained savings.

This discovery was initiated through billing evidence and manual investigation, not autonomous remediation.

## 10. Final Investigation Results

- 31 regression tests passed.
- Five successful live investigation tools.
- 25 evidence-backed findings.
- Zero failed scans.
- Billing totals reconciled.
- Automatic remediation disabled.
- Human review required.

The final live execution received an unintended investigation objective of "yes." Verification using the intended default objective remains outstanding.

## 11. Engineering Lessons

- Agentic reasoning requires controlled tool execution.
- Financial mathematics should be deterministic.
- Resource existence does not establish resource waste.
- API activity does not establish billable usage.
- Security concerns do not automatically establish compliance violations.
- Missing evidence must be explicitly acknowledged.
- Structural validation does not guarantee factual accuracy.
- Execution limits do not guarantee financial spending limits.
- Human oversight remains essential.

## 12. Final Engineering Principle

The burden of proof belongs to the conclusion, not the confidence of the LLM.

## 13. Release Classification

Functional proof of concept.

Production readiness has not been established.