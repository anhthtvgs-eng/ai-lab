---
project: AI Engineering Enterprise Platform
document_version: 1.3
updated: 2026-08-09
status: Official inheritance record
---

# HANDOVER — START HERE

## PROJECT
AI Engineering Enterprise Platform: Enterprise-grade personal AI engineering platform on Windows 11 for transportation infrastructure engineering.

## SOURCE OF TRUTH
Roadmap → milestone/order/scope.
Repository → implementation.
Test/CI → quality/regression.
Git → stable checkpoint/history.
Architecture Baseline/ADR → boundaries/direction.

## LAST TECHNICAL CHECKPOINT
`1e77186 feat(bootstrap): register provider runtime metadata`

Bootstrap/runtime/integration tests: 19 passed.
Full regression: 67 passed.
Pre-commit hooks: PASS.
Provider runtime metadata registration acceptance criteria: PASS.

## LAST CONFIRMED SHARED GOVERNANCE CHECKPOINT

`19675d9 docs(governance): correct checkpoint consistency`

At verification time:

- local `main`, `origin/main` and `origin/HEAD` were synchronized;
- working tree was clean;
- `git diff --check` passed;
- cached diff was clean.

The live Git HEAD must be verified from the repository. This section records the predecessor shared checkpoint and does not attempt to contain the hash of its own future governance commit.

## LAST CLOSED CAPABILITY
Bootstrap Runtime Metadata Registration.

Confirmed flow:
`ProviderRuntimeConfigBuilder.build("mock")`
→ `ProviderRuntimeMetadata.from_config(runtime_config.config)`
→ DI registration as `provider_runtime_metadata`.

Confirmed evidence: resolvable from DI container; matches config; no secret; distinct from `ProviderRuntimeConfig`; lifecycle unchanged.

## NEXT APPROVED STEP

**Provider Ownership / Instance Model Clarification — OI-001**

### Confirmed evidence

Application path:

`ProviderRuntimeConfigBuilder`
→ `ProviderFactory`
→ one provider runtime instance
→ Container + `ProviderManager` + `ProviderLifecycleManager`.

Router path:

`ProviderRegistry`
→ provider class
→ `ProviderRouter._create_provider()`
→ new transient provider instance.

### Required outcome

Establish an explicit contract for:

- creation authority;
- runtime owner;
- lifetime and reuse;
- registration responsibilities;
- lifecycle authority;
- Router instance-acquisition boundary;
- shutdown and deregistration semantics;
- object-identity acceptance tests.

### Completed initial action

Existing ownership, lifecycle, factory, registry, Router and bootstrap tests
were read. Independent gate correction then required explicit human governance
approval before the Architecture Gate could be rerun.

Do not modify production code during the initial review.

### Approved governance clarification

Human governance approval selected **Option A1 — Application Runtime-Scope
Ownership with Router Deferral**:

- the composed Application runtime scope is semantic owner of the
  Application-path provider instance;
- Factory construction and reference retention do not imply lifetime
  ownership;
- Container, `ProviderManager` and `ProviderLifecycleManager` hold non-owning
  service, catalog/lookup and lifecycle-delegation references respectively;
- `Provider.shutdown()` terminates the lifecycle of the current instance, and
  the same instance must not be initialized or started again under OI-001;
- Application-object restart and construction of a new runtime scope remain
  intentionally undecided and are not implementation objectives of OI-001;
- `Application.stop()` is not complete reference disposal; final-release
  authority belongs to the Application runtime scope, without an approved
  concrete disposal API;
- Router remains an orchestrator and does not gain Application-path ownership,
  general lifecycle authority or final-release authority;
- current Router direct construction remains an implementation fact and is not
  an OI-001 mandate for rewrite;
- concrete Router acquisition/execution and result-reference semantics are
  deferred to a later explicitly approved Roadmap step;
- no deregistration, duplicate, replacement, hot-swap or versioning API or
  policy is approved.

The official Roadmap does not currently define the exact name or scope of
OI-002: **KHÔNG ĐỦ DỮ LIỆU**. Do not infer it from historical discussion.

### Required next action

After the governance-only incorporation commit is verified, rerun the OI-001
Architecture Gate against that checkpoint. Do not design the test delta or
modify production code until the required gates pass.

### Excluded scope

No Router integration, capability routing, vendor adapters, Load Balancer/Failover redesign, MCP, RAG, Agents, Observability or AIOps.

## CHAT / CONVERSATION GOVERNANCE
- Do not open a new chat for each small technical operation.
- Keep one approved capability in the same chat through audit, design, tests, implementation, review, commit and governance synchronization.
- Open a new chat only when there is an independent scope, deliverable, approved milestone/capability or architectural/technical responsibility boundary.
- Chat is execution context and historical evidence; it is not Source of Truth for implementation.
- Before opening a new chat, synchronize the authoritative Project Sources and confirm the repository/Git checkpoint.
- When a new chat is appropriate, the assistant must explicitly provide:
  1. `OPEN NEW CHAT`;
  2. the boundary reason;
  3. the proposed chat name;
  4. the authoritative Sources to read;
  5. the confirmed repository checkpoint;
  6. a bootstrap/handover prompt.

## DO NOT DO AUTOMATICALLY
No new numbering, Roadmap expansion, Router integration, vendor adapters, MCP, RAG, Agents, Observability or AIOps merely because they were discussed.

Do not treat the mypy lifecycle typing mismatch between `BaseProvider` and `ProviderLifecycleProvider` as the next approved capability. It remains a recorded diagnostic finding until the Roadmap explicitly authorizes work on it.
