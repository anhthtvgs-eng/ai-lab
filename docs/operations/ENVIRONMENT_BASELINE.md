---
project: AI Engineering Enterprise Platform
document_version: 1.0
updated: 2026-08-07
status: Official inheritance baseline
---

# ENVIRONMENT BASELINE

## CONFIRMED
- Windows 11 primary workstation.
- Repository convention: `C:\ai-lab`.
- Python project with virtual environment.
- Git/GitHub workflow.
- Docker-ready; WSL2/Docker Desktop are part of the long-term environment architecture.
- Quality tooling used across checkpoints includes `py_compile`, Ruff, Ruff format, Black, isort, pytest and pre-commit; mypy appears in earlier quality gates.

Do not freeze tool versions here without current repository/environment evidence. Re-audit before the next implementation step.
