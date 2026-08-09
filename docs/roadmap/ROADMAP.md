---
project: AI Engineering Enterprise Platform
document_version: 1.4
updated: 2026-08-09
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

**KHÔNG ĐỦ DỮ LIỆU**.

No later capability, milestone or OI-002 through OI-006 work is authorized by
the closure of OI-001.
