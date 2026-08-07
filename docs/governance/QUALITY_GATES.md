---
project: AI Engineering Enterprise Platform
document_version: 1.0
updated: 2026-08-07
status: Official inheritance baseline
---

# QUALITY GATES

## MANDATORY WORKFLOW
1. Confirm official Roadmap.
2. Audit repository and test baseline.
3. Architecture design and rationale.
4. Small-scope implementation.
5. Compile/lint/format/tests.
6. Targeted, integration and full regression tests.
7. Architecture Review and Code Review.
8. Refactor if needed.
9. Stage exact scope; inspect cached diff and pre-commit.
10. Commit and confirm clean worktree.

## ARCHITECTURE GATE
Evaluate architectural correctness, contract correctness, implementation correctness, test coverage, regression safety, operational usability, extensibility, maintainability, security/failure isolation and Git traceability.

No milestone transition until Architecture Gate and Quality Gate pass.
