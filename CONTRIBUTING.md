# Contributing

This independent academic prototype demonstrates AI-assisted anti-scalping purchase protection using synthetic data. Contributions should preserve its deterministic risk analysis, evidence grounding and human review workflow.

## Getting started

1. Fork or clone the repository.
2. Follow the environment setup instructions in `README.md`.
3. Create a branch for your change, for example `git switch -c fix/review-validation`.
4. Make a focused change and update relevant tests and documentation.

## Testing

Run these commands from the project root before submitting changes:

```bash
python -m pytest -q
python evaluate.py
python benchmark.py
```

Use `python -m streamlit run app.py` to manually verify affected workflows. Live Gemini testing is optional and requires the configuration described in `README.md`. Do not report an offline test-client result as a live API result.

## Development guidelines

- Keep modules focused and use clear names and readable Python code.
- Preserve policy-based purchase limits, explainable risk indicators and human decision authority.
- Add tests for new behavior, boundary cases and failure handling.
- If scoring weights, thresholds or policies change, document the rationale and evaluate the effects.
- Update architecture diagrams and validation documentation when behavior changes.
- Use descriptive commit messages and avoid unrelated changes in the same commit.

## Data, security and responsible AI

- Use synthetic transactions and policies only. Do not include real customer information or proprietary retailer data.
- Never commit API keys, credentials, local environment files or other secrets. Configure Gemini using environment variables.
- Keep Gemini optional. Its role is limited to prioritizing supplied evidence; it must not invent indicators, change scores or make customer decisions.
- Preserve output validation, missing-policy abstention and deterministic fallback behavior.
- Review and test AI-assisted code before accepting it. Document material AI assistance, corrections and limitations in `ai_interactions.md`.
- Do not claim production security, fairness or reliability based solely on synthetic prototype tests.

## Submitting a change

Open a pull request describing the problem, the proposed change, affected modules, test results and any remaining limitations. Include synthetic reproduction steps or screenshots when useful. Do not include sensitive information in issues, screenshots or pull requests.

Contributions should be consistent with the repository license. Only submit material you have permission to contribute. This project is not affiliated with or endorsed by Games Workshop.
