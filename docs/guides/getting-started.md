# Getting started

BOND film package implementing paired artifact-forgery detection, rail min-cost flow and trainset circulation, and concealed-device sweep/source localization behind the frozen bond-api MissionProvider contract.

## Setup and checks

```bash
uv sync --locked --extra dev
uv run --no-sync pytest tests/ --cov=src --cov-fail-under=90
```

- Documentation map: [../README.md](../README.md)
- Verification commands: [../verification.md](../verification.md)
- Standard contract: [../repository-standard.md](../repository-standard.md)
- Manuscript: [../manuscript/README.md](../manuscript/README.md)
