---
project: AI Engineering Enterprise Platform
document_version: 1.2
updated: 2026-08-09
status: Official issue record
---

# OPEN ISSUES

Issues do not become approved work without explicit Roadmap authorization.

## ACTIVE / NEXT APPROVED

- OI-001: **Provider Ownership / Instance Model Clarification**. Repository evidence confirms a lifecycle-managed Bootstrap/Factory instance path and a separate Router direct-instantiation path. The approved work is limited to clarifying and establishing the ownership, lifetime, reuse, lifecycle and instance-acquisition contract before Router integration.

## OPEN

- OI-002: Provider Router is not yet confirmed on the real execution path.
- OI-003: Router / Load Balancer / Failover implementation boundaries need continued verification.
- OI-004: Capability-based routing is not evidenced as complete.
- OI-005: Real OpenAI/Claude/Gemini/local provider adapters are not evidenced as complete.
- OI-006: ProviderFactory maturity beyond current construction responsibilities remains to be validated as providers expand.

These open issues are **not new milestones** and are not automatically included in OI-001.

## RESOLVED

- OI-007: Bootstrap Runtime Metadata Registration was implemented and committed at technical checkpoint `1e77186`; acceptance criteria and regression evidence passed.
- OI-008: The Markdown inheritance set was adopted into the repository at `9c26c37`, synchronized at governance checkpoint `4a8a08c`, corrected at shared governance checkpoint `19675d9`, and published to `origin/main`.
