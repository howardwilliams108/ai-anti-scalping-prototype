# Model Card — Risk Analysis and Review Assistant

**Project:** Games Workshop AI-Assisted Anti-Scalping Purchase Protection System  
**Course:** CEN4010 | **Validation date:** December 5-6, 2026

## 1. Intended use

This course prototype supports review of synthetic orders for high-demand products. It identifies purchasing patterns that may require attention and presents evidence to a simulated human reviewer. A risk flag is not proof of scalping. The system is not intended to classify customer guilt, process payments or automatically block real customers.

## 2. Risk analysis

The risk analyzer uses deterministic rules, not a trained machine-learning classifier. Product-specific purchase limits are retrieved from a synthetic policy repository using the product ID.

| Indicator | Trigger | Weight |
|---|---|---:|
| Purchase-limit violation | Quantity exceeds retrieved limit | 2.0 |
| Repeated rapid attempts | At least 3 recent attempts | 1.5 |
| Multiple similar orders | At least 2 similar orders | 1.0 |
| Unusual checkout speed | Supplied checkout time below 5 seconds | 0.5 |

The score is the sum of triggered weights (0–5). Scores below 1 are NORMAL; scores from 1 to below 2 are UNCERTAIN; scores of 2 or more are REVIEW_REQUIRED. Missing policy evidence produces POLICY_REVIEW_REQUIRED without a score. The weights and thresholds are synthetic design choices, not Games Workshop rules or calibrated probabilities.

## 3. Optional AI review assistant

Gemini only prioritizes triggered evidence for human review. The configured model used successfully during local validation was `gemini-3.5-flash-lite`. Its availability may change; the model name is supplied through `GEMINI_MODEL` rather than hard-coded.

The assistant sends a minimized context containing the policy source and version, score, analysis status and triggered evidence (integer IDs, names, facts and weights). Customer IDs, order IDs and reviewer comments are excluded from this context. The model must return a JSON array containing every supplied integer evidence ID exactly once. The application renders the original facts locally rather than displaying unrestricted generated prose.

| Brief status | Meaning |
|---|---|
| NOT_REQUIRED | No additional brief needed for a normal order or empty evidence set |
| RULE_BASED | Local explanation without Gemini |
| AI_ASSISTED | Valid model-proposed evidence ordering accepted |
| FALLBACK | Invalid response or exception; local evidence ordering retained |
| ABSTAINED | No approved policy evidence; human review required |

The assistant cannot modify purchase rules, risk scores, transaction statuses or reviewer decisions. Missing policies and normal orders skip the model call.

## 4. Evaluation evidence

| Validation activity | Observed result |
|---|---|
| Automated unit tests | 27/27 passed locally |
| Offline scenario evaluation | 7/7 passed using an injected client |
| Manual Streamlit demonstrations | 4/4 passed: normal, limit violation, correction, missing policy |
| Live Gemini: ORD-105 | AI_ASSISTED; score 5.0; all four indicators retained |
| Live Gemini: ORD-106 | AI_ASSISTED; score 1.5; only repeated attempts included |
| External dependency failure | FALLBACK preserved original evidence and review status |
| Local backend benchmark | 100/100 synthetic orders processed; all within 2 seconds |
| Fresh-clone unit testing | 27/27 passed in a clean Python virtual environment |
| Fresh-clone offline evaluation | 7/7 passed using an injected client |
| Fresh-clone backend benchmark | 100/100 orders processed; NR-01 and NR-02 passed |
| Fresh-clone Streamlit | Successfully executed without Gemini |

Guardrail tests include empty responses, unsupported or duplicate IDs, missing IDs, invalid ID types, unexpected JSON structures, API exceptions and abstention without a model call. The initial Gemini model returned HTTP 404; changing the environment configuration resolved the availability problem without changing the source code or weakening validation.

The two successful live scenarios provide representative evidence, not a general accuracy or reliability estimate. The broader live evaluation harness has not been recorded. See [VALIDATION.md](VALIDATION.md) for test procedures and results.

## 5. Human review and traceability

A simulated reviewer may approve, correct, reject or escalate a flagged order. Corrections require a reason. The service preserves the original analysis separately from the recorded decision and rejects repeated review submissions. Escalation remains pending external follow-up. Policy references, analysis, review briefs and reviewer actions are recorded in the session audit history.

## 6. Fairness, privacy and limitations

- Legitimate customers may trigger risk indicators; repeated attempts caused by checkout difficulties are one example. False negatives are also possible.
- Synthetic inputs and policies do not establish real-world detection accuracy or fairness. No model training or calibration on actual customer data was performed.
- Only synthetic evidence should be submitted to the optional external API. API credentials must remain outside the repository.
- Reviewer identity is simulated; production authentication and authorization are not implemented. Audit records are in memory, not durable storage.
- The backend benchmark measures sequential local analysis, not browser latency, concurrent traffic or Gemini performance.
- The prototype has no connection to Games Workshop's production systems. Real purchase enforcement, payment processing and external escalation are outside scope.

Any future change to weights, policy coverage, model configuration or prompt behavior should be reviewed and evaluated against the existing tests and representative scenarios before release.
