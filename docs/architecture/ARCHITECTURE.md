---
project: AI Engineering Enterprise Platform
document_version: 1.2
updated: 2026-08-10
status: Official architecture baseline
---

# ARCHITECTURE BASELINE

## CONFIRMED
- Application/domain must not depend directly on vendor SDK.
- Provider ≠ Model.
- `ProviderDefinition` = declarative contract.
- `ProviderRegistry` = identity/registration/lookup/discovery; no instantiate, health-check or routing.
- `ProviderFactory` = construction.
- Runtime concerns are separated into lifecycle, health, metrics, routing and failover.
- Credentials/secrets remain isolated from application/domain and safe runtime metadata.

Current construction path recorded:
`ProviderRuntimeConfigBuilder → ProviderRuntimeConfig → ProviderFactory → MockProvider → ProviderManager/ProviderLifecycleManager → Application`.

Security boundary:
`ProviderRuntimeConfig = ProviderConfig + ProviderSecret`, while `ProviderRuntimeMetadata` contains non-secret operational metadata only.

Capability-aware routing, neutral MCP/tool gateway, RAG and engineering-domain plugins are confirmed architectural directions, but details not approved by Roadmap remain PROPOSED.

## PROVIDER OWNERSHIP AND INSTANCE MODEL — OI-001

The approved model is **Option A1 — Application Runtime-Scope Ownership with
Router Deferral**.

### Application runtime scope

- The composed Application runtime scope is the semantic owner of the
  Application-path provider instance. Ownership does not require a direct
  `Application.provider` field and does not belong merely to an individual
  reference holder.
- `ProviderFactory` constructs the provider. Construction does not grant
  semantic ownership, lifecycle, routing or final-release authority.
- The DI Container retains a non-owning service reference.
- `ProviderManager` retains a non-owning runtime catalog/lookup reference. It
  is not the semantic owner, lifecycle authority, final-release authority or
  automatically the Router acquisition authority.
- `ProviderLifecycleManager` retains a non-owning lifecycle-delegation
  reference. It manages lifecycle operations but is not the semantic owner,
  Factory, Router, replacement authority or final-release authority.

The governing distinctions are:

`creates instance ≠ owns instance`

`retains reference ≠ owns lifetime`

`manages lifecycle ≠ owns lifetime`

### Lifetime, shutdown and disposal

- Provider lifetime begins when the constructed instance is incorporated into
  the Application runtime composition graph, and the instance belongs to one
  Application runtime scope.
- Cross-Application or cross-runtime sharing is not approved by OI-001.
- `Provider.shutdown()` terminates the lifecycle of the current provider
  instance. That same instance must not be initialized or started again unless
  a future Roadmap decision approves restartable-instance semantics.
- Application-object restart semantics remain intentionally undecided.
  Creation of a new runtime scope after an Application restart is neither
  approved by OI-001 nor prohibited as a future Roadmap decision. OI-001 must
  not introduce implementation solely for restart or runtime-scope
  reconstruction.
- `Application.stop()` is not equivalent to complete reference disposal:
  stop/shutdown and reference disposal are distinct.
- Final-release/disposal authority belongs to the Application runtime scope.
  OI-001 does not approve a concrete disposal API, automatic reference
  clearing or deregistration ordering.

### Registry and Router boundaries

- `ProviderRegistry` remains the registration/lookup/discovery boundary and
  does not own runtime instances. Runtime lifetime/disposal is separate from
  definition/implementation registration. No Registry unregister API is
  approved by OI-001.
- Router orchestrates. It is not the Application-path semantic owner, general
  lifecycle authority or final-release authority and must not absorb
  `ProviderLifecycleManager` responsibility.
- Router direct construction is a current implementation fact. OI-001 neither
  promotes it to approved target ownership architecture nor mandates an
  immediate Router rewrite.
- Concrete Router acquisition/execution semantics, including acquisition
  mechanism, managed versus independently managed runtime, shared identity,
  health interaction and `route()` result ownership/borrowing, are deferred to
  a later explicitly approved Roadmap step.

OI-001 does not approve concrete deregistration APIs, duplicate/replacement
policy, hot swap or versioning. Existing behavior remains implementation fact,
not approved architecture policy.

## CURRENT IMPLEMENTATION FACTS — PROVIDER HEALTH & METRICS

The following findings describe repository state at governance checkpoint
`20c6b01`. They are **not** the approved target Health/Metrics architecture.
Target contracts remain subject to the upcoming Architecture Design and
Architecture Gate.

- The Application path exposes provider health through
  `ProviderLifecycleManager` as `dict[str, bool]`.
- The Router path separately uses `ProviderHealthMonitor` and
  `ProviderHealth`.
- `MockProvider` currently derives health directly from lifecycle state.
- `ProviderMetricsCollector` currently identifies metrics using
  `provider_name`; no approved runtime-instance identity contract exists.
- Metrics are currently primarily exercised in the Router path and are not
  composed into the Application runtime path.
- `ProviderHealth` currently includes latency/performance-like information,
  but approved architecture has not defined the boundary between health
  observation and performance metrics.
- Dedicated independent contract tests for `ProviderHealthMonitor`,
  `ProviderHealth`, `ProviderMetrics` and `ProviderMetricsCollector` are not
  established; much current coverage is indirect through Router tests.

The audit baseline was **28 targeted tests passed** and **68 full-regression
tests passed**.

This section does not decide a unified Health model, unified Metrics model,
runtime-instance metrics identity, Application/Router composition model,
health/performance separation implementation, new abstraction or public API.
