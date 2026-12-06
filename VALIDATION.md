# Prototype Validation

Games Workshop AI-Assisted Anti-Scalping Purchase Protection System  
CEN4010 | Local validation: December 5, 2026

## 1. Results at a glance

| Activity | Observed result |
|---|---|
| Automated tests | 27/27 passed (0.03 seconds on latest recorded run) |
| Offline evaluation | 7/7 passed using an injected test client |
| Manual Streamlit demonstrations | 4/4 representative workflows passed |
| Live Gemini | Independent API check and two Streamlit scenarios passed after configuration fix |
| External dependency failure | Rule-based fallback preserved the score, evidence and review status |
| Backend benchmark | 100/100 orders processed; both quality targets met |

These are controlled prototype results using synthetic data, not measurements of real-world scalping detection accuracy.

## 2. Reproduce the automated checks

From the repository root, using the project Python environment:

```powershell
python -m pip install -r requirements.txt
python -m pytest -q
python evaluate.py --output evaluation_offline.json
python benchmark.py
```

The offline evaluation checks scores, analysis statuses, brief statuses, final review statuses, preservation of the original result and expected model-call counts. The injected client returns a valid ordering of supplied evidence IDs; it is not a live Gemini call.

| Scenario | Analysis | Brief | Final status | Result |
|---|---|---|---|---|
| Normal | NORMAL | NOT_REQUIRED | NORMAL | Pass |
| Limit boundary | NORMAL | NOT_REQUIRED | NORMAL | Pass |
| Limit violation | REVIEW_REQUIRED | AI_ASSISTED | REJECTED | Pass |
| Repeated attempts | UNCERTAIN | AI_ASSISTED | CORRECTED | Pass |
| Combined signals | REVIEW_REQUIRED | AI_ASSISTED | ESCALATED | Pass |
| Unknown policy | POLICY_REVIEW_REQUIRED | ABSTAINED | ESCALATED | Pass |
| Limited book | REVIEW_REQUIRED | AI_ASSISTED | REJECTED | Pass |

In this table, AI_ASSISTED denotes the injected-client path. Regression tests also check duplicate orders, duplicate reviews, missing correction reasons and tampered results.

## 3. Manual Streamlit demonstrations

Run `python -m streamlit run app.py`. Use unique synthetic order IDs within each session. For these four cases, similar order count was 0 and checkout time was 20 seconds. Gemini was not enabled.

| Order | Product ID | Quantity | Attempts | Observed score | Original analysis | Recorded outcome |
|---|---|---:|---:|---:|---|---|
| ORD-101 | GW-LAUNCH-BOX | 1 | 0 | 0 | NORMAL | NORMAL |
| ORD-102 | GW-LAUNCH-BOX | 3 | 0 | 2.0 | REVIEW_REQUIRED | REJECTED |
| ORD-103 | GW-LAUNCH-BOX | 1 | 3 | 1.5 | UNCERTAIN | CORRECTED |
| ORD-104 | GW-UNKNOWN-PRODUCT | 1 | 0 | Not evaluated | POLICY_REVIEW_REQUIRED | ESCALATED |

- **Normal:** POLICY-001 v1.0 retrieved; no review required.
- **Limit violation:** quantity 3 exceeds synthetic limit 2; rule-based brief and rejection recorded in audit history.
- **Correction:** repeated attempts triggered review; the simulated reviewer corrected the candidate finding using a synthetic explanation. Original score and status remain in the audit history.
- **Unknown policy:** no rule invented, no score calculated, brief ABSTAINED, human escalation recorded. External follow-up remains pending and is outside the prototype.

## 4. Live Gemini and failure handling

Install optional dependencies and configure the model in the same PowerShell session used to launch the application:

```powershell
python -m pip install -r requirements-ai.txt
$key = Read-Host "Enter Gemini API key" -AsSecureString
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new("", $key).Password.Trim()
Remove-Variable key
$env:GEMINI_MODEL = "gemini-3.5-flash-lite"
python -c "from gemini_client import GeminiClient; print(GeminiClient()('Return only a JSON array containing the strings E1 and E2.'))"
python -m streamlit run app.py
```

The model ID above was used successfully during the recorded session; availability may change. Never publish credentials. The independent API check returned `["E1", "E2"]`; this checks transport and JSON response, not the application's integer-ID validator.

| Live scenario | Inputs (quantity, attempts, similar orders, checkout seconds) | Observed result |
|---|---|---|
| ORD-105 | 3, 3, 3, 4 | AI_ASSISTED; score 5.0; all four indicators preserved; REVIEW_REQUIRED |
| ORD-106 | 1, 3, 0, 20 | AI_ASSISTED; score 1.5; only repeated attempts included; UNCERTAIN |

Both successful cases retained POLICY-001 v1.0, left the review decision pending and recorded REVIEW_BRIEF in the audit history.

### Observed failure and resolution

The application initially returned FALLBACK. The model environment variable was configured, but the independent client then returned HTTP 404 NOT_FOUND for `gemini-2.5-flash`. The API recommended `gemini-3.5-flash-lite`. Changing the environment variable resolved the observed model availability error without modifying source code or weakening guardrails. The fallback brief retained the original local evidence and review status.

The assistant accepts only a complete JSON array of integer evidence IDs, each appearing exactly once. Malformed, missing, extra or duplicate IDs and exceptions trigger fallback. Facts are rendered locally. The two live cases demonstrate representative behavior, not universal prompt reliability.

Optional broader live evaluation (not yet recorded):

```powershell
python evaluate.py --gemini --output evaluation_live.json
```

This calls the configured model for four eligible scenarios; quota or charges may apply. A fallback is safe behavior but does not count as a successful live brief in this harness.

## 5. Quality attribute benchmark

Command: `python benchmark.py`. Workload: 100 sequential synthetic launch-box orders using one local OrderService, varying quantity, recent attempts and similar order counts. Checkout time was fixed at 20 seconds. Timing covers initial backend analysis, not Gemini or browser rendering.

| Metric | Observed value |
|---|---:|
| Orders submitted | 100 |
| Orders processed without exception | 100 |
| Processing success rate | 100% |
| Within two seconds | 100% |
| Average analysis time | 0.000028 s |
| Maximum analysis time | 0.000133 s |

| Requirement | Acceptance target | Result |
|---|---|---|
| NR-01: Response time | At least 90% within 2 seconds | Pass (100%) |
| NR-02: Reliability | At least 99% processed successfully | Pass (100%) |

Processing success here means the analysis returned without an exception; it does not establish correctness of every benchmark result. Functional correctness is checked separately by the tests and evaluation harness. No concurrent or production workload was measured.

## 6. Evidence index

Suggested repository location: `evidence/screenshots/`. The filenames below are proposed names for the screenshots collected during local testing; copy the actual screenshots there before publishing. This document does not itself include or verify the presence of those files.

| Evidence | Suggested filename |
|---|---|
| Unit tests and offline evaluation | automated_validation.png |
| Normal order | demo_01_normal_purchase.png |
| Limit violation and brief | demo_02_purchase_limit_violation.png; demo_02_rule_based_review_brief.png |
| Rejection audit | demo_02_human_rejection.png |
| Uncertain order and correction | demo_03_uncertain_purchase.png; demo_03_human_correction.png |
| Missing policy and escalation | demo_04_policy_abstention_escalation.png |
| Fallback | gemini_fallback_validation.png |
| Independent API success | gemini_api_verification.png |
| Live multi-indicator brief | gemini_live_integration_success.png |
| Live single-indicator brief | gemini_prompt_reliability.png |
| Benchmark | quality_attribute_benchmark.png |

Crop unrelated terminal paths, browser information and personal data where practical. Do not publish API keys or private stakeholder correspondence.

## 7. Remaining limitations and release checks

Reviewer identity is simulated, not authenticated. Audit and review state are held in session memory. Synthetic policies and weights are not Games Workshop production rules. No real orders, payments, production traffic, or real-world fairness and detection accuracy were evaluated. Human review decisions are simulated outcomes, not actual customer actions.

Before submission, review the documentation against the implementation, add evidence files, publish the repository and verify setup from a fresh clone. Record the actual repository and demonstration access in the final PDF.

## Fresh-Clone Reproducibility Testing

**Date:** December 6, 2026

The published GitHub repository was cloned into a separate directory and tested using a newly created Python virtual environment.

The initial dependency installation failed because of Windows path length limitations. The issue was resolved by cloning the repository into a shorter directory outside OneDrive. No source-code changes were required.

### Validation Results

| Test | Result | Status |
|---|---|---|
| Dependency installation | Successful | PASS |
| Automated unit tests | 27/27 passed | PASS |
| Offline evaluation | 7/7 passed | PASS |
| Successful transactions | 100/100 | PASS |
| Processing reliability | 100% | PASS |
| Transactions within 2 seconds | 100% | PASS |
| Average response time | 0.000029 seconds | PASS |
| Maximum response time | 0.000138 seconds | PASS |
| NR-01: Response time | Target satisfied | PASS |
| NR-02: Reliability | Target satisfied | PASS |
| Streamlit application | Successfully launched | PASS |
| Rule-based review brief | RULE_BASED | PASS |
| UML rendering on GitHub | 4/4 diagrams | PASS |

### Conclusion

The fresh-clone testing demonstrates that the core prototype can be installed and executed independently from the original development environment without enabling Gemini.

The benchmark measures local, sequential backend processing using synthetic data. These results do not establish production scalability, real-world detection accuracy or external API performance.