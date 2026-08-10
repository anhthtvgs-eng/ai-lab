---
project: AI Engineering Enterprise Platform
document_version: 1.5
updated: 2026-08-10
status: Official roadmap record
---

# OFFICIAL ROADMAP RECORD

**Không thay đổi hoặc tự bổ sung Roadmap trong hồ sơ này. Roadmap là Source of Truth về tên, thứ tự, dependency và phạm vi milestone.**

## CONFIRMED ROADMAP PRINCIPLES
Evolution sequence đã ghi nhận:
1. Foundation & Testing.
2. Observability & Operations.
3. AI Diagnostics.
4. Self-Healing.
5. AI Operations Center.

Thứ tự bắt buộc: **Testing → Observability → AIOps**.

Provider sequence đã ghi nhận:
**Definition → Validation → Registry → Factory → Runtime Instance → Lifecycle/Health/Metrics → Router/Failover.**

Boundary:
**Definition describes → Registry discovers → Factory creates → Lifecycle manages → Health observes → Metrics measures → Router orchestrates.**

## CURRENT POSITION

Capability vừa đóng: **Provider Ownership / Instance Model Clarification —
OI-001**.

Technical checkpoint:
`00601a9 fix(providers): enforce terminal shutdown lifecycle`.

Governance checkpoint:
`89c1e29 docs(governance): approve application runtime ownership`.

## CLOSED — PROVIDER OWNERSHIP / INSTANCE MODEL CLARIFICATION — OI-001

**Provider Ownership / Instance Model Clarification — OI-001**

### Repository evidence

Application runtime path currently constructs one provider instance through:

`ProviderRuntimeConfigBuilder`
→ `ProviderFactory`
→ provider runtime instance.

The same instance is then referenced by:

- DI Container;
- `ProviderManager`;
- `ProviderLifecycleManager`.

The Router path currently uses a separate construction model:

`ProviderRegistry`
→ provider class
→ `ProviderRouter._create_provider()`
→ direct `provider_class()` instantiation.

This was the ownership and lifetime boundary addressed by OI-001. Concrete
Router acquisition/execution remains deferred.

### Approved objective

Clarify and establish the provider runtime ownership and instance model before Router integration or further provider expansion.

The completed work determined:

1. authoritative creation authority;
2. authoritative runtime-instance owner;
3. instance lifetime and reuse policy;
4. relationship between Container, `ProviderManager` and `ProviderLifecycleManager`;
5. lifecycle-management authority;
6. Router restrictions or approved instance-acquisition mechanism;
7. shutdown and deregistration semantics;
8. instance-identity acceptance criteria.

### Approved governance clarification

**Option A1 — Application Runtime-Scope Ownership with Router Deferral** is
approved for OI-001.

- The Application runtime scope is the semantic owner of the Application-path
  provider instance. Ownership belongs to the composed runtime scope, not to
  any individual reference holder.
- `ProviderFactory` constructs the instance but does not own its lifetime.
- The DI Container holds a non-owning service reference; `ProviderManager`
  holds a non-owning runtime catalog/lookup reference; and
  `ProviderLifecycleManager` holds a non-owning lifecycle-delegation reference.
- The provider lifetime begins when the constructed instance is incorporated
  into the Application runtime composition graph. General sharing across
  Application or runtime scopes is not approved.
- `Provider.shutdown()` terminates the lifecycle of the current provider
  instance. The same instance must not be initialized or started again unless
  a future Roadmap decision explicitly approves restartable-instance
  semantics.
- Application-object restart and reconstruction of a new runtime scope remain
  intentionally undecided. OI-001 neither approves them nor introduces
  implementation to support them.
- `Application.stop()` is not complete reference disposal. Final release and
  disposal authority belongs to the Application runtime scope, but OI-001 does
  not approve a concrete disposal API or automatic reference clearing.
- Router remains an orchestrator, not the Application-path semantic owner,
  general lifecycle authority or final-release authority. Its current direct
  construction path remains an implementation fact, not an approved target
  ownership architecture and not an OI-001 mandate for immediate rewrite.
- Concrete Router acquisition/execution semantics are deferred to a later
  explicitly approved Roadmap step. The official Roadmap does not currently
  define the exact name or scope of OI-002: **KHÔNG ĐỦ DỮ LIỆU**.
- OI-001 separates runtime-instance lifetime from Registry
  definition/implementation registration, but does not approve deregistration
  APIs, ordering, duplicate handling, replacement, hot swap or versioning.

Closure evidence:

- Architecture Gate: **PASS**;
- Test-Delta Design Gate: **PASS**;
- Corrective Implementation Review: **PASS**;
- targeted provider-factory tests: **4 passed**;
- full regression: **68 passed**;
- terminal shutdown of the current provider instance is enforced by technical
  checkpoint `00601a9`;
- Application-object restart remains intentionally undecided;
- Router acquisition/execution remains deferred;
- no disposal, deregistration, duplicate, replacement, hot-swap or versioning
  policy was introduced.

### Approved implementation flow

Repository audit
→ ownership and instance graph
→ target ownership contract
→ architecture rationale
→ contract/test delta
→ minimal implementation only if required
→ targeted and full regression
→ Architecture Review and Code Review
→ Git checkpoint
→ governance synchronization.

### Boundaries

This approved step does **not** authorize:

- Router integration into Bootstrap or Application;
- capability-aware routing;
- Load Balancer or Failover redesign;
- vendor adapters;
- multi-provider orchestration;
- MCP, RAG or Agents;
- Observability or AIOps;
- secret/config redesign.

OI-002 through OI-006 remain open issues and are not automatically approved work.

Mọi nội dung từng mang nhãn “đề xuất” hoặc numbering chưa được phê duyệt rõ ràng vẫn là **PROPOSED / NOT APPROVED**.

## NEXT APPROVED STEP

**Provider Runtime Health & Metrics Architecture Definition**.

This capability is the approved step immediately after OI-001. It has no
Milestone/OI identifier and must not be called OI-002 without a separate human
governance decision.

Approved sequence:

Provider Runtime Instance / OI-001 ownership clarification
→ Provider Runtime Health & Metrics Architecture Definition
→ future Roadmap step — **NOT YET APPROVED**.

### Approved objective

Define and lock the provider-runtime Health and Metrics architecture contract
after OI-001 clarified runtime-instance ownership and lifecycle, establishing
the observability boundary that precedes any future Router/Failover decision.

The governing sequence and responsibility chain remain:

Runtime Instance → Lifecycle / Health / Metrics → Router / Failover

Lifecycle manages → Health observes → Metrics measures → Router orchestrates.

### Approved scope

- read-only repository audit of current provider Health and Metrics behavior;
- current-state Health and Metrics contracts and responsibility boundaries;
- lifecycle-state relationship to health observation;
- provider identity/runtime-instance relationship to metrics;
- Provider, Lifecycle, Health and Metrics responsibility boundaries;
- implementation/test-protected contracts and remaining gaps;
- target Health/Metrics architecture at contract and responsibility level;
- test-delta design without implementation;
- Architecture Gate evaluation before implementation is considered.

### Explicit exclusions

This approval does not authorize:

- an OI-002 identifier or any new OI numbering;
- Router integration or acquisition/execution redesign;
- Failover or Load Balancer implementation/redesign;
- capability-aware routing or provider-selection policy;
- Application restart or new-runtime-scope semantics;
- disposal/reference-clearing or deregistration APIs;
- duplicate, replacement, hot-swap or versioning policy;
- vendor SDK/API integration;
- MCP, RAG, Agents or engineering-domain plugins;
- Self-Healing, automatic restart/provider switching or controlled automation;
- production implementation.

### Prerequisites and gates

- OI-001 is CLOSED;
- `89c1e29` and `00601a9` are ancestors of synchronized stable checkpoint
  `a99db88`;
- worktree/index is clean before repository audit;
- this governance decision is incorporated into the official Roadmap;
- OI-001 ownership/lifecycle boundaries remain unchanged unless a separate
  governance decision explicitly changes them;
- repository audit precedes architecture design;
- architecture design/review precedes Test-Delta Design Gate;
- Roadmap Incorporation Verification, Repository Baseline Verification,
  Current-State Contract & Boundary Audit, Architecture Design Review,
  Architecture Gate and Test-Delta Design Gate must pass in order;
- implementation requires separate human authorization.

### Authorization

- Governance documentation: **APPROVED**.
- Repository audit/analysis: **APPROVED after Roadmap incorporation**.
- Architecture design: **APPROVED after repository audit**.
- Test-delta design: **APPROVED after architecture design/review**.
- Implementation: **NOT AUTHORIZED**.

OI-002 through OI-006 remain open issues and are not automatically approved
work. The capability after this architecture-definition step remains
**NOT YET APPROVED**.
