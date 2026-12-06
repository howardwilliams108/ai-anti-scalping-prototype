# Games Workshop AI-Assisted Anti-Scalping Purchase Protection System

CEN4010 — Principles of Software Engineering | Howard Lowe Jr.

## Overview

High-demand Games Workshop releases can sell out before customers have a fair opportunity to buy them. This independent course prototype explores how purchase rules, explainable risk indicators and human review could support fairer access. It uses synthetic orders and policies, not live store data.

The system retrieves product-specific purchase limits, evaluates purchasing patterns, and routes flagged or uncertain orders to a simulated reviewer. An optional Gemini assistant organizes verified evidence without changing the risk score or deciding the outcome. A review flag is not proof of scalping.

## Solution architecture

```mermaid
flowchart TD
    U[Order source] --> UI[Streamlit interface]
    H[Simulated reviewer] --> UI
    UI --> S[OrderService]
    S --> P[PolicyRepository]
    S --> R[RiskAnalyzer]
    S --> A[In-memory status and audit history]
    UI --> B[AIReviewAssistant]
    S -->|Recorded evidence| B
    B -->|Optional evidence ordering| G[Gemini API]
    G -->|Evidence IDs| B
    B -->|Validated brief or fallback| UI
```

The Decision Intelligence design separates deterministic analysis from optional AI assistance. See [architecture and sequence diagrams](diagrams/architecture.md) for details.

## Setup

Prerequisites: Python 3.13 (used for local validation), Git and a terminal. A Gemini API key is optional.

After cloning the repository, open its root folder in VS Code. In Windows PowerShell, run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If activation is blocked, use `.\.venv\Scripts\python.exe` instead of `python` in the installation and execution commands below. Keep dependencies isolated from other projects.

## Run the prototype

```powershell
python -m streamlit run app.py
```

Open the local URL shown in the terminal (normally `http://localhost:8501`). The application runs without an API key. A public deployment is not currently available; these are the local demonstration instructions.

Enter synthetic order information, select **Analyze Order**, inspect the policy and indicators, and optionally prepare a review brief. For flagged orders, select a reviewer action and record the decision. The audit history preserves the original analysis and subsequent actions. Use a unique order ID for each submission.

### Demonstration scenarios

Use checkout time 20 seconds and zero similar orders for these examples. Use a unique synthetic customer ID for each order.

| Product ID | Quantity | Recent attempts | Expected analysis | Example review action |
|---|---:|---:|---|---|
| GW-LAUNCH-BOX | 1 | 0 | NORMAL (0.0) | Not required |
| GW-LAUNCH-BOX | 3 | 0 | REVIEW_REQUIRED (2.0) | REJECT |
| GW-LAUNCH-BOX | 1 | 3 | UNCERTAIN (1.5) | CORRECT, with a reason |
| GW-UNKNOWN-PRODUCT | 1 | 0 | POLICY_REVIEW_REQUIRED (not evaluated) | ESCALATE |

These are simulated decisions, not actual order processing. Escalation remains pending external follow-up.

## Risk rules and AI boundaries

| Indicator | Prototype condition | Weight |
|---|---|---:|
| Purchase-limit violation | Quantity exceeds retrieved limit | 2.0 |
| Repeated rapid attempts | At least 3 recent attempts | 1.5 |
| Multiple similar orders | At least 2 similar orders | 1.0 |
| Unusual checkout speed | Less than 5 seconds | 0.5 |

Scores below 1.0 are `NORMAL`; scores from 1.0 to below 2.0 are `UNCERTAIN`; scores of 2.0 or above are `REVIEW_REQUIRED`. Missing policies bypass scoring. The synthetic launch-box limit is 2 and the limited-book limit is 1. These values are not official Games Workshop rules or calibrated probabilities.

The assistant may order supplied evidence IDs. Python validates that each ID occurs exactly once and renders the original local facts. Invalid or failed AI output uses a deterministic fallback. Missing policy evidence causes abstention. The assistant cannot alter scores, statuses or reviewer decisions.

## Optional Gemini configuration

Install the additional dependency:

```powershell
python -m pip install -r requirements-ai.txt
$secureKey = Read-Host "Enter Gemini API key" -AsSecureString
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new("", $secureKey).Password
$env:GEMINI_MODEL = "gemini-3.5-flash-lite"
```

This model worked in the December 5, 2026 local verification. Availability may change; configure an accessible compatible model if needed. Launch Streamlit from the same terminal and select **Use Gemini** before preparing a brief. Send synthetic evidence only. Never commit API keys or private data.

## Run tests and evaluation

```powershell
python -m pytest -q
python evaluate.py --output evaluation_offline.json
python review_demo.py
python benchmark.py
```

Optional live checks (require configured Gemini credentials and may consume API quota):

```powershell
python review_demo.py --gemini
python evaluate.py --gemini --output evaluation_live.json
```

## Validation results

Observed on the developer's computer on December 5, 2026:

| Activity | Result |
|---|---|
| Automated tests | 27/27 passed |
| Offline evaluation (injected client) | 7/7 passed |
| Manual Streamlit demonstrations | 4/4 passed |
| Live Gemini | Two successful representative Streamlit cases |
| Fallback | Preserved evidence and status when the previous model was unavailable |
| Backend benchmark | 100/100 synthetic orders processed without exceptions |
| NR-01 response time | 100% within 2 seconds (target 90%) |
| NR-02 controlled reliability | 100% (target 99%) |

The sequential backend benchmark measured an average of 0.000028 seconds and a maximum of 0.000133 seconds. It excludes Gemini, browser latency and concurrent traffic. The results do not establish real-world detection accuracy or production reliability. The full seven-case live evaluation has not yet been recorded.

## Project structure

```text
app.py                  Streamlit interface
models.py               Order, risk, review and audit records
services.py             Validation, orchestration and review status
analyzer.py             Deterministic weighted risk analysis
policy_repository.py    Synthetic policy lookup
review_assistant.py     Evidence validation and brief generation
gemini_client.py        Optional model adapter
evaluate.py             Scenario evaluation harness
benchmark.py            Local backend benchmark
demo.py                 Command-line order demonstration
review_demo.py          Review brief demonstration
tests/                  Automated tests
diagrams/               Architecture and sequence models
requirements.txt        Core dependencies
requirements-ai.txt     Optional AI dependency
pytest.ini              Test configuration
```

Supporting documents: [Validation record](VALIDATION.md), [model card](model_card.md), and [AI collaboration record](ai_interactions.md).


### Windows Installation Troubleshooting

If dependency installation fails because of Windows path length limitations, clone the repository into a shorter directory outside OneDrive:

```powershell
cd $HOME
git clone https://github.com/howardwilliams108/ai-anti-scalping-prototype.git gw-verify
cd gw-verify
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

This solution was successfully verified during fresh-clone testing on December 6, 2026. No changes to the prototype source code were required.
## Limitations

- No affiliation with Games Workshop or connection to its live store, inventory or payment systems.
- Synthetic policies, indicators and weights are not verified against real customer activity.
- Reviewer identity is simulated; production authentication and authorization are not implemented.
- Audit history and status are held in memory and do not survive a server restart.
- External escalation, production load testing and population-level fairness evaluation are outside the prototype.

## Repository And License

The prototype is published on GitHub under the MIT License.

- [GitHub Repository](https://github.com/howardwilliams108/ai-anti-scalping-prototype)
- [MIT License](LICENSE)
- [Contribution Guidelines](CONTRIBUTING.md)
- [Validation Evidence](evidence/screenshots/)

Contributors must use synthetic or authorized data and must not publish credentials or confidential information.