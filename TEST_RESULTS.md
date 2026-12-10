# AWS AI Cost Optimizer — Test Results

Version: 1.0

Test date: December 5, 2026

## 1. Regression Test Summary

| Test Suite | Passed | Failed |
|---|---:|---:|
| Financial calculations | 7 | 0 |
| Evidence validation | 14 | 0 |
| Agent integration | 10 | 0 |
| Total | 31 | 0 |

Execution time: 0.040 seconds.

Overall regression result: PASS.

## 2. Financial Calculation Testing

- Accurate financial calculations.
- Incomplete billing scan detection.
- Incomplete pagination detection.
- Service total reconciliation.
- Daily total reconciliation.
- Invalid billing period rejection.
- Zero-spending handling.

Result: 7 of 7 passed.

## 3. Evidence Validation Testing

- Evidence finding generation.
- Financial total verification.
- Estimated billing identification.
- Account-level spending change attribution.
- Stopped instance classification.
- Insufficient utilization evidence handling.
- Encryption concern classification.
- SageMaker cost attribution limitations.
- CloudTrail activity interpretation.
- Missing evidence handling.
- Failed evidence handling.
- Simulated unattached EBS detection.
- Unique finding identifiers.
- Human review and remediation safety flags.

Result: 14 of 14 passed.

## 4. Agent Integration Testing

- Successful grounded investigation.
- Incorrect AWS account rejection.
- Unauthorized tool rejection.
- Unexpected parameter rejection.
- Failed evidence collection.
- Incomplete model response.
- Duplicate tool request prevention.
- Tool execution limit enforcement.
- Iteration limit enforcement.
- Bedrock connection failure handling.

Result: 10 of 10 passed.

## 5. Live AWS Integration Test

| Metric | Result |
|---|---|
| Successful investigation tools | 5 |
| Failed scans | 0 |
| Evidence-backed findings | 25 |
| Input tokens | 10,873 |
| Output tokens | 1,833 |
| Total tokens | 12,706 |
| Billing reconciliation | Passed |
| Structural validation | Passed |
| Automatic remediation | Disabled |
| Human review | Required |

Final agent status: READY FOR HUMAN REVIEW.

## 6. Evidence Grounding Verification

The live investigation confirmed that unrestricted LLM narrative was excluded from the official grounded report.

Unsupported interpretations involving SageMaker infrastructure costs, VPC cost attribution, and potential resource waste remained in the separate AI draft.

Financial calculations and evidence classifications were generated deterministically using Python.

## 7. Regression Test Command

python -m unittest test_financial_calculations test_evidence_validation test_agent_integration -v

## 8. Testing Limitations

- Regression integration tests use mocked AWS and Bedrock responses.
- The live investigation used actual AWS services.
- The final live investigation received an unintended objective of "yes."
- Default-objective verification remains outstanding.
- Positive zombie detection was tested using simulated evidence.
- Structural validation does not guarantee universal factual accuracy.
- Production-scale load and performance testing have not been completed.
- Private evidence fixtures must be sanitized before public distribution.

## 9. Engineering Acceptance

Core proof-of-concept functionality: PASS.

Production readiness: Not established.

All infrastructure remediation remains subject to human approval.

---

Author: Romero Micheaux