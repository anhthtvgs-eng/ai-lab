---
project: AI Engineering Enterprise Platform
document_version: 1.4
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
They were the input to the Architecture Design and Gate; the approved target
contract is recorded separately below.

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

## TARGET ARCHITECTURE — PROVIDER RUNTIME HEALTH & METRICS

Architecture Design Review: **PASS**.

Architecture Gate: **PASS**.

The selected architecture is **Option B — Canonical Health/Metrics contracts
with deferred concrete integration/composition**. Application and Router paths
share authoritative contract semantics, while concrete wiring, migration and
Router integration remain deferred.

### Health semantics and contract

Provider Health is a point-in-time observation of runtime operability. It is
not lifecycle state, routing eligibility, readiness policy or accumulated
performance.

The canonical Health semantics distinguish:

- logical provider identity;
- runtime-instance identity semantics;
- `HEALTHY`, `UNHEALTHY` and `UNKNOWN` outcomes;
- observation timestamp;
- health-check latency as observation metadata;
- an optional sanitized diagnostic reason.

`HEALTHY` means a probe completed and confirmed operational ability.
`UNHEALTHY` means a probe completed and confirmed non-operational status.
`UNKNOWN` means no reliable observation was obtained. Lifecycle state may
constrain whether observation is meaningful but does not itself prove Health.
Readiness is consumer policy based on lifecycle eligibility and an appropriate
Health observation; it is not silently collapsed into either concept.

`ProviderHealthMonitor` owns probe orchestration, normalization, timing,
timestamping and safe diagnostic capture. `ProviderHealth` represents the
canonical point-in-time observation. Provider implementations supply the
provider-specific probe signal. Boolean health is compatibility/projection
behavior, not the canonical target contract.

### Metrics semantics and contract

Provider Metrics represent accumulated request/performance measurements, not
current Health. Their semantic scope includes request, success and failure
counters, request-latency aggregates, usage/token counters and update time,
correlated to logical provider and runtime-instance identities.

`ProviderMetricsCollector` owns Metrics recording and aggregation. It must not
become runtime-instance owner, lifecycle authority, canonical Health observer
or Router. `ProviderMetrics` represents accumulated measurements or a
consumer-facing view; independent consumers must not become competing
recording authorities.

Health-check latency is metadata of one Health observation. It is distinct
from ordinary request-performance latency and must not be silently recorded as
the same Metrics measurement. Future telemetry export is deferred.

### Identity and lifetime

Both logical provider identity and runtime-instance identity are required for
Health/Metrics correlation. Logical identity supports provider-level reporting
and compatibility. Runtime-instance identity prevents same-name distinct
instances from being silently merged across terminal lifetimes.

This contract preserves OI-001: the Application runtime scope remains the
semantic owner of its provider instance, and shutdown terminates that
instance's lifecycle. Concrete identifier type, generation, persistence,
cross-process behavior and reconstructed-runtime-scope behavior are deferred.

#### Runtime-instance identity attachment clarification

The approved identity model is **runtime-scope-bound, externally propagated
opaque runtime-instance identity**.

- Every concrete provider runtime instance has exactly one opaque identity for
  that instance lifetime.
- The Application runtime scope is the semantic authority responsible for
  binding identity to an Application-path provider instance. A future
  composition mechanism may execute the binding mechanically without gaining
  semantic ownership or identity authority.
- Identity is bound after provider construction and before the instance is
  exposed into the Application runtime composition graph, registered with
  runtime reference holders or observed by canonical Health/Metrics
  components.
- The identity is immutable for the concrete instance lifetime. Terminal
  shutdown does not mutate, recycle or transfer it.
- Every newly constructed provider instance receives a distinct identity,
  including when its logical provider identity matches a previous or
  concurrently visible instance.
- `ProviderHealthMonitor` consumes an already-bound identity; it neither
  generates nor independently discovers identity. Canonical `ProviderHealth`
  observations carry logical provider and runtime-instance identities.
- `ProviderMetrics` and `ProviderMetricsCollector` use already-bound logical
  and runtime-instance identities and do not create runtime identity.
- The canonical semantic correlation key is
  `(logical_provider_identity, runtime_instance_identity)`.
- Distinct instances with the same logical identity remain distinct in
  canonical Health and Metrics data and must not be silently merged.
- Name-only compatibility behavior is valid only where exactly one runtime
  instance is guaranteed for that logical identity. Ambiguous name-only
  resolution must fail explicitly rather than silently select or merge an
  instance; no exception type or API signature is approved here.
- Deterministic opaque fake identities may be used in contract tests without
  selecting the production representation or generation mechanism.

Semantic authority and mechanical implementation remain distinct. This
clarification does not require `Application`, Bootstrap, `ProviderFactory`,
Container, `ProviderManager`, `ProviderLifecycleManager`,
`ProviderHealthMonitor` or `ProviderMetricsCollector` to generate identity.

Concrete representation, encoding, generation mechanism and implementation
location, property/parameter/context/registration API, persistence,
serialization, cross-process/global uniqueness, reconstructed-runtime-scope
identity and Router-side binding remain deferred.

### Responsibility and composition boundaries

- Provider implementation owns provider operations and the provider-specific
  probe signal, not observation metadata, aggregation, routing or global
  Metrics.
- `ProviderLifecycleManager` owns lifecycle delegation. It is not the
  canonical Health observer, Metrics collector or runtime owner.
- `ProviderHealthMonitor` observes Health but does not own lifecycle, runtime
  instances or routing.
- `ProviderHealth` is an observation, not a probe executor, history store or
  policy decision.
- `ProviderMetricsCollector` records and aggregates Metrics but does not own
  Health, lifecycle, runtime instances or routing.
- Application remains the OI-001 runtime-scope semantic owner and consumes
  Health for its readiness/startup policy; it is not the Health producer.
- Router may consume the canonical contracts only in a future separately
  approved step. It gains no Application-path ownership or lifecycle
  authority from this design.

Contract unification does not authorize concrete Application or Router
composition. Current `dict[str, bool]` and name-keyed behavior may remain
compatibility projections during a future separately authorized migration,
but they are not the canonical target semantics.

### Security boundary

Health/Metrics contracts must not expose credentials, secrets, secret-bearing
configuration, prompts, responses or sensitive request payloads. Identities
and diagnostic reasons must be non-secret operational metadata. Diagnostic
information entering observations, Metrics, logs or shared metadata must be
sanitized.

### Deferred / not decided

- concrete runtime-instance identifier type and generation;
- identity persistence, cross-process identity and reconstructed-scope
  identity;
- Application-object restart and new-runtime-scope reconstruction;
- separate liveness contract;
- `DEGRADED` outcome and thresholds;
- observation freshness/expiry and Health-history retention;
- telemetry export;
- immutable versus mutable Metrics representation;
- concrete Application and Router Health/Metrics composition;
- Router acquisition/execution and result ownership;
- general Observability, AIOps and Self-Healing;
- disposal, deregistration, replacement, hot swap and versioning.

### Out of scope

Router/Failover integration or redesign, Load Balancer policy,
capability-aware routing, provider-selection policy, vendor integration, MCP,
RAG, Agents, controlled automation, production APIs and implementation remain
outside this architecture-incorporation step.

## APPLICATION RUNTIME IDENTITY BINDING AND CANONICAL HEALTH COMPOSITION

Architecture status: **APPROVED**.

Architecture Design Review: **PASS**.

Architecture Gate: **PASS**.

### Selected architecture

The selected architecture is an immutable external Application-runtime binding
created by composition after `ProviderFactory` construction and before any
Application-path runtime registration, exposure or canonical Health
observation.

`ProviderRuntimeBinding` associates:

- the concrete provider reference; and
- its opaque runtime-instance identity.

The binding is composition-owned and immutable. It is not a lifecycle manager,
Registry, runtime metadata object, routing handle or disposal token. It does
not transfer semantic ownership or identity authority away from the
Application runtime scope.

The exact provider object referenced by the binding is the object registered
with the Container, `ProviderManager` and `ProviderLifecycleManager`.
`ProviderFactory` remains construction-only. `ProviderLifecycleManager`
remains lifecycle-delegation authority only.

#### Pre-exposure candidate-set validation clarification

Application composition is mechanically responsible for constructing the
complete local candidate `ProviderRuntimeBinding` set before provider-runtime
publication begins. The composition mechanism validates the complete candidate
set before performing any provider-runtime registration, Container exposure or
canonical Health composition.

Validation requires:

- every candidate binding has a non-empty, valid opaque runtime-instance
  identity; and
- runtime-instance identities are unique within the same Application runtime
  scope.

The authoritative order is:

`ProviderFactory` construction
→ runtime identity generation
→ local candidate binding creation
→ complete candidate-set validation
→ `ProviderManager` registration
→ `ProviderLifecycleManager` registration
→ Container provider/binding exposure
→ canonical Health composition or observation
→ Application readiness decision.

If candidate validation fails, composition fails explicitly before any
provider or binding is exposed. No `ProviderManager` registration,
`ProviderLifecycleManager` registration, Container provider/binding exposure
or canonical Health observation may occur. Exact exception type, message,
helper name and internal collection representation remain implementation and
Test-Delta matters. Disposal of constructed but unexposed candidates remains
deferred.

This validation is mechanical enforcement by the composition root. The
Application runtime scope remains the semantic identity authority and provider
owner. Validation grants composition no lifecycle, readiness, routing or
disposal authority, and grants no additional authority to the Container or
either manager.

No new long-lived manager, Registry or service is required or approved. A
composition-local pure validation operation may be used as an implementation
and test seam. `ProviderRuntimeBinding` remains the only approved runtime
binding value concept.

The current one-provider production path passes through the same validation as
a one-element local candidate set. A synthetic two-binding validation test is
permitted solely to prove runtime-scope uniqueness. This does not approve
multi-provider configuration, routing, lifecycle orchestration, selection,
Load Balancer or Failover behavior.

Explicit validation remains required when UUID4 is the mechanical generator.
Uniqueness is required only within one Application runtime scope; no global,
cross-process, persistence, reconstruction, restart or Router-side identity
guarantee is introduced.

### Application-path identity generation clarification

The authoritative semantic contract remains **opaque immutable
runtime-instance identity**. The public and architectural carrier remains
`str`; consumers must not depend on UUID-specific parsing, layout, version or
other UUID semantics.

For this capability's current Application-path implementation, UUID4 rendered
through the opaque string carrier is approved as the default mechanical
production generation mechanism. This approval is implementation-path
specific and does not make UUID4 the platform-wide semantic identity type.

UUID4 is not an authorization or security identifier. This selection creates
no persistence, serialization, global-uniqueness, cross-process or
reconstructed-runtime-scope contract. Router-side identity generation remains
deferred. A future architecture may replace the mechanical generator while
preserving the opaque identity semantic contract. Deterministic injected
identity factories remain permitted for tests.

Every concrete Application-path provider instance receives exactly one
non-empty identity for its instance lifetime. Different concrete instances
within the relevant Application runtime scope receive different identities.
Identity is never transferred or recycled, and terminal shutdown does not
mutate it.

### Canonical Health and readiness composition

`ProviderHealthMonitor` receives the provider from the binding and its
already-bound runtime-instance identity. It does not generate, discover or own
identity. The resulting `ProviderHealth` logical identity and runtime identity
must match the bound provider and binding.

Application readiness is based on canonical `ProviderHealth` observations,
not `ProviderLifecycleManager.health_all()` as the authoritative source. The
approved readiness policy is:

- at least one composed provider binding exists; and
- every current canonical observation is `HEALTHY`.

`UNHEALTHY`, `UNKNOWN`, an empty binding collection, or a missing/invalid
runtime identity rejects readiness. Missing identity is a composition-contract
failure and must not silently fall back to canonical observation with
`runtime_instance_identity=None`.

Boolean Health compatibility and provider `health_check()` may remain, but
they are subordinate compatibility contracts. Application remains the
readiness-policy authority. Probe failures remain normalized to `UNKNOWN` with
sanitized diagnostics, and no successful `APPLICATION_STARTED` state or event
may be produced when readiness fails.

### Security boundary

Runtime identity is correlation metadata only. It conveys no ownership,
authorization or trust. Identity and Health data must exclude credentials,
secret-bearing configuration, prompts, responses and sensitive payloads.
Production identity generation must not derive values from secrets or user
content, and raw probe failure content must not enter canonical diagnostics.

### Explicitly deferred

This architecture does not authorize or decide Application Metrics
composition; Router acquisition/execution or canonical composition;
Router-side identity binding; Failover; Load Balancer/provider-selection
policy; restart or runtime reconstruction; disposal or reference clearing;
deregistration; replacement, hot swap or versioning; identity persistence or
serialization; global/cross-process identity semantics; Health freshness,
expiry, history, liveness or `DEGRADED`; telemetry export; Observability,
Diagnostics/AIOps or Self-Healing; vendor adapters; MCP; RAG; or Agents.

Test-Delta Design, production implementation and test modification remain
separately controlled and are not authorized by this architecture approval.
