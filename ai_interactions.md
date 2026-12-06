# AI Collaboration and Change Record

Games Workshop AI-Assisted Anti-Scalping Purchase Protection System  
CEN4010 | December 5-6, 2026

## Purpose and boundaries

ChatGPT assisted with requirements, architecture, candidate Python code, tests, debugging and documentation. The project remains a separate, bounded prototype using synthetic orders and policies. The developer selects the scope, checks the proposed changes, runs the software and is responsible for the final submission.

Gemini is an optional runtime assistant. It may prioritize triggered evidence IDs, but cannot create purchase rules, calculate risk scores or make review decisions. The application validates the returned integer IDs and renders only local facts.

## Material assistance and change decisions

| AI assistance / candidate change | Rationale and disposition | Validation evidence |
|---|---|---|
| Requirements and system diagrams | Retained stakeholder need and bounded decision-support workflow; revised diagrams after instructor feedback. | Assignment 1 and 2 reports; diagrams revised to reflect implementation and all four successfully rendered on GitHub. |
| Separate data models, analyzer, service and Streamlit interface | Keep responsibilities separate and core logic independently testable. | Initial seven tests passed; normal and review paths demonstrated. |
| Weighted risk indicators | Adapted the Week 6 recommender technique; retained synthetic weights rather than claiming real Games Workshop thresholds. | Boundary, repeated-attempt and combined-signal evaluation cases passed. |
| Controlled policy lookup | Adapted Week 7 grounding; reject invented limits when no policy is available. | ORD-104: no score, ABSTAINED brief and recorded ESCALATED status. |
| Optional Gemini adapter and constrained prompt | Adapted Week 8 context preparation, dependency injection and guardrails; preserve deterministic analysis. | Offline guardrail tests and live ORD-105/106 briefs. |
| Review workflow refinement | Separate original analysis from current review status; reject duplicate IDs/reviews and require a correction reason. | Regression tests; ORD-102 rejection and ORD-103 correction recorded. |
| Evaluation harness and benchmark | Compare expected and actual results; measure initial backend processing against NR-01 and NR-02. | 7/7 offline scenarios; 100/100 benchmark orders processed. |
| Documentation revisions | Replace planned validation claims with observed evidence and retain limitations. | README, VALIDATION, model card and AI collaboration record revised; repository published on GitHub. Final personal review remains required. |

## Rejected or revised approaches

- A replacement e-commerce website was not selected; the project addresses purchase review rather than rebuilding the store.
- Automatic customer classification or blocking based solely on risk scores was not selected; a flag is not proof of scalping.
- A free-text AI decision or explanation was not selected. Gemini returns an ordering of existing integer evidence IDs; the application rejects malformed, duplicate, missing or unsupported IDs and uses local fallback.
- A full RAG platform or merged PawPal+ application was not selected. A small controlled policy repository is sufficient for this prototype.
- The previous report and interface were revised where diagrams or review-status presentation were unclear. Original risk findings remain separate from simulated human decisions.

## Debugging and validation record

| Observed issue | Response | Outcome |
|---|---|---|
| Standalone pytest command unavailable | Run `python -m pytest -q`. | Tests executed successfully. |
| Streamlit/Starlette dependency conflict | Diagnosed environment mismatch and used project isolation. | Streamlit subsequently launched; clean virtual environment installation and execution verified on December 6, 2026. |
| PowerShell did not support `-MaskInput` | Used `Read-Host -AsSecureString` and a session environment variable instead. | Python confirmed API key presence without displaying the key. |
| Gemini returned FALLBACK; model configuration and availability issues | Configured `GEMINI_MODEL`, then isolated the API call. The API returned 404 for `gemini-2.5-flash`; switched to its suggested `gemini-3.5-flash-lite`. | Independent JSON response and two live Streamlit briefs succeeded; no source change or guardrail removal required. |
| Benchmark file initially not found | Reran after the file became available. | Both benchmark requirements passed. |
| Windows path length limitation | Cloned the repository into a shorter directory outside OneDrive and created a new virtual environment. | Dependencies installed successfully and all fresh-clone tests passed. |
| Mermaid sequence diagram rendering failure | Replaced two semicolons in sequence diagram notes with commas. | All four architecture and UML diagrams rendered successfully on GitHub. |
| GitHub repository creation rate limit | Temporarily postponed publication and continued working on the final report. | Repository subsequently created and source code successfully published. |

## Developer validation evidence

The developer ran the following checks locally on December 5, 2026 and provided screenshots of the results:

- `python -m pytest -q`: 27/27 passed (original recorded run: 0.03 seconds).
- `python evaluate.py`: 7/7 passed using an injected test client, not live Gemini.
- Four manual Streamlit workflows: normal purchase, purchase-limit rejection, simulated false-positive correction and missing-policy escalation.
- Live Gemini: ORD-105 retained all four triggered indicators and score 5.0; ORD-106 retained only repeated attempts and score 1.5. Both retained their original review status.
- Observed fallback preserved the local evidence and review status when the AI-assisted path failed.
- `python benchmark.py`: 100/100 sequential synthetic orders processed, all within two seconds; average 0.000028 s, maximum 0.000133 s.

### Fresh-Clone Verification

On December 6, 2026, the developer cloned the published
GitHub repository into a separate directory and created
a clean Python 3.13 virtual environment.

- Dependency installation succeeded after resolving the
  Windows path length limitation.
- Automated unit tests: 27/27 passed.
- Offline evaluation: 7/7 passed.
- Backend benchmark: 100/100 orders processed.
- Average backend response time: 0.000029 seconds.
- Maximum backend response time: 0.000138 seconds.
- NR-01 and NR-02: PASS.
- Streamlit successfully executed without Gemini.
- All four UML diagrams rendered successfully on GitHub.

These results demonstrate reproducible local operation within the defined prototype scope.

See [VALIDATION.md](VALIDATION.md) for reproducible commands and detailed results. The benchmark measures local backend execution, not browser latency, Gemini latency or concurrent production traffic.

## Reference and remaining limitations

The separate [PawPal+ AI project](https://github.com/howardwilliams108/ai-pawpal) informed the use of deterministic processing, context preparation, model adapters, guardrails and evaluation. Its results are not evidence for this system.

The anti-scalping prototype does not use real Games Workshop transaction data or internal policies. Reviewer identity is simulated, audit storage is in memory, escalation requires external follow-up, and real-world detection accuracy is unknown. The two successful live scenarios do not establish universal prompt reliability. No API keys or private stakeholder material should be published.

The repository has been published, the diagrams have been revised against the implementation, and fresh-clone installation and execution have been successfully verified.
The developer remains responsible for reviewing and accepting AI-assisted code and documentation, inspecting repository contents for sensitive information, and understanding the submitted work.

This record describes observed work; it does not certify that every AI suggestion has received independent human review.