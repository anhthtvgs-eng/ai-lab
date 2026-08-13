---
project: AI Engineering Enterprise Platform
document_version: 2.2
updated: 2026-08-13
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

## ROUTER RUNTIME ACQUISITION AND EXECUTION OWNERSHIP

Capability status: **CLOSED / COMPLETE**.

Architecture Design: **COMPLETE / HUMAN APPROVED**.

Architecture Design Review: **PASS**.

Architecture Gate: **PASS**.

Selected architecture: **Option D1 — Neutral Runtime Acquisition Boundary
with Operation-Scoped Borrowed Runtime Access**.

Architecture decision: **D-017 — COMMITTED / AUTHORITATIVE**.

Architecture incorporation: **COMPLETE**.

Architecture checkpoint:
`ad60e8d3cf9026822f51b2599435116826f03d22` — **STABLE / COMMITTED**.

Prior architecture-status synchronization checkpoint:
`84748af547e9d99ddf5ff0cc0282e5605ab37b66` — **COMPLETED / COMMITTED**.

Test-Delta Design readiness: **READY**.

Test-Delta Design authorization: **AUTHORIZED BY HUMAN GOVERNANCE**.

Test-Delta Design: **COMPLETE**.

Test-Delta Design Gate: **PASS**.

Technical implementation: **COMPLETE** at
`c4d1c92d8254045569a0b4805d99b1747dd2c61f`.

Historical closure is preserved at
`4fccbf7869b91494ed968aad5933459357216310`. A post-closure
**D-017 TECHNICAL CONFORMANCE CORRECTION** completed at
`c2fbbc90e0bbea897a30f62b62d6d9112dac1c4e`; D-017 conformance is
**RESTORED** without changing this architecture decision.

Post-Implementation Architecture Review: **PASS**.

Post-Implementation Architecture Gate: **PASS**.

Implementation Review: **PASS**.

### Current implementation fact

The authoritative `ProviderRouter.route()` path now receives a neutral
owner-backed acquisition dependency composed from the existing validated
`ProviderRuntimeBinding`. Acquisition returns immutable operation-scoped
restricted access carrying immutable `logical_provider_identity` and the
already-bound opaque `runtime_instance_identity` together with the existing
synchronous `BaseProvider.generate()` execution capability. The owner-backed
boundary derives the logical identity from the authoritative bound provider and
the runtime identity from `ProviderRuntimeBinding`.

Router generates neither identity, performs no Registry rediscovery and
receives no raw `BaseProvider`. Router neither constructs nor lifecycle-manages
the target runtime. Acquisition before lifecycle start and after terminal
shutdown fails closed; acquisition and execution errors crossing Router are
sanitized. `route()` returns the eager execution result, not `BaseProvider`, and
acquisition failure has no Registry or direct-construction fallback.

Legacy Router `health()` and `performance()` remain compatibility-only surfaces.
Any transient direct construction retained behind those surfaces is not part of
the authoritative D-017 execution path and was not redesigned by this
capability.

### Approved target flow

The approved semantic flow is:

`owning runtime scope`
→ approved provider construction and composition
→ runtime identity binding
→ lifecycle management
→ neutral runtime acquisition boundary
→ operation-scoped borrowed runtime access
→ one synchronous Router execution
→ eager execution result
→ borrowed access ends
→ owning scope retains lifecycle and final-release authority.

This is a semantic architecture boundary, not approval of a concrete class,
module, protocol, method signature, exception hierarchy or dependency-injection
API. It is not a general lease manager, runtime registry, Router-owned pool,
ownership transfer, disposal framework, Failover design, Load Balancer design
or Metrics design.

### Semantic ownership and Router role

For the current Application path, the Application runtime scope remains the
semantic owner. Generally, the runtime-composition scope that constructs,
identity-binds, registers and lifecycle-manages a runtime remains its semantic
owner.

The neutral acquisition boundary is not an owner. Router remains an
orchestrator and temporary execution consumer. Acquisition does not transfer
semantic ownership, lifecycle authority, identity authority or final-release
authority to Router or its caller.

Router may request eligible access, receive safe correlation metadata, use the
restricted execution surface and produce an execution result. Router must not
construct target-path runtimes, generate or replace identity, perform lifecycle
transitions, transfer ownership, perform final release or expose secret-bearing
configuration.

### Neutral acquisition boundary and borrow semantics

The owning runtime scope delegates mechanical access through a neutral
acquisition boundary so Router does not depend directly on Application or its
composition internals. The semantic acquisition result contains at least the
equivalent of:

`(logical_provider_identity, runtime_instance_identity, execution_access)`

plus evidence that lifecycle eligibility has been established. This notation
does not define a public API. Execution access is restricted and cannot grant
lifecycle or final-release authority.

Borrow lifetime is one synchronous acquisition/execution operation. The
runtime remains owned by its owning scope, cannot be transferred, and must not
escape as the authoritative result. At operation completion Router drops its
local borrowed access. No explicit release API, lease token, reference count or
general disposal mechanism is required for this synchronous model.

Sequential acquisition may return the same concrete runtime while its owning
scope remains active and the runtime remains eligible. Its identity remains
unchanged. Every newly constructed concrete runtime receives a distinct
identity. Pooling, locking, concurrent acquisition and lazy, streaming or
asynchronous results that retain runtime dependency remain deferred.

### Acquisition and failure semantics

Acquisition fails closed and returns no access when:

- no eligible runtime is available;
- the candidate runtime is terminal;
- required initialization or start has not completed;
- runtime identity is missing or blank;
- logical/runtime identity correlation is inconsistent;
- the owning runtime scope is inactive; or
- the acquisition authority cannot safely attest eligibility.

No direct-construction fallback is permitted. Errors crossing the boundary are
sanitized. Exact exception classes, result types, messages and retry behavior
remain implementation and Test-Delta matters.

### Lifecycle and execution eligibility

The owning runtime scope and its approved lifecycle authority remain
responsible for initialization, start, stop and shutdown. Router receives only
already-lifecycle-eligible access and must not perform lazy initialization or
any lifecycle transition.

Minimum acquisition eligibility is a valid owning-scope binding, a
non-terminal runtime, completed required initialization and start, an active
owning scope that permits use, and valid runtime identity.

Lifecycle eligibility is distinct from canonical Health eligibility and from
provider-selection policy. Canonical `HEALTHY` is not part of this acquisition
boundary. Router canonical Health composition remains deferred. If approved
later, Health must observe the exact acquired runtime with its bound identity,
not a second transient instance.

### Runtime identity boundary

Router receives already-bound opaque runtime-instance identity as operational
correlation metadata. Router does not generate identity, infer it from logical
name or object address, replace it, recycle it or treat it as authorization.
Missing, blank or mismatched identity rejects acquisition before access is
returned.

### Result and reference lifetime

The target Router operation does not return a raw `BaseProvider` as its
authoritative execution result. Borrowed runtime access remains internal to the
synchronous operation. Router returns an eager execution value, which may
outlive the call under its own result contract. The caller receives no provider
ownership, lifecycle authority or final-release authority.

The former `route() -> BaseProvider` behavior is **MIGRATED / REJECTED AS
TARGET**. No raw-provider compatibility adapter was introduced. Lazy, streaming
or asynchronous results require a future explicit lifetime contract.

### Final release and disposal boundary

Final-release authority remains with the owning runtime scope. Router does not
dispose, deregister, clear runtime references or terminate runtime ownership.
Ending a synchronous borrow means only dropping Router's operation-local
reference.

General disposal/deregistration is not a prerequisite for Option D1 because
Router owns no runtime and creates no long-lived acquisition resource. General
disposal, unregister ordering, restart, reconstruction, replacement, hot swap
and versioning remain deferred.

### Registry, manager and Application boundaries

`ProviderRegistry` remains the provider implementation definition catalog. It
may register, look up and enumerate implementation definitions. It does not
instantiate target runtimes, own runtimes, bind identity, manage lifecycle or
become runtime acquisition authority.

`ProviderManager` remains a non-owning runtime reference/catalog holder and is
not automatically promoted into Router acquisition authority.

Application runtime scope is the initial implemented owner source. The neutral
boundary may later be backed by Application composition, but Router must not
depend directly on the Application object, Container internals,
`ProviderManager` internals, `ProviderLifecycleManager` internals or
secret-bearing runtime configuration. Another approved owning runtime scope
may support the same acquisition semantics without changing Router.

### Health, Metrics, Failover and Load Balancer boundaries

Acquisition supplies only logical identity, runtime identity, restricted
execution access and lifecycle eligibility for future canonical correlation.
It does not authorize Router canonical Health, Health freshness/expiry or
`DEGRADED`; Metrics recording/ranking/composition; telemetry export; or
Observability.

Failover and Load Balancer remain deferred and out of scope. They may later rely
on stable identity, acquisition semantics and same-instance observation and
execution, but this decision defines no retry/fallback order, recovery,
threshold, ranking or provider-selection algorithm.

### Security boundary

Acquisition metadata contains no credentials. `ProviderSecret` and raw
secret-bearing runtime configuration are not exposed to Router. Runtime
identity is correlation metadata, not authorization. Acquisition access cannot
be forged into ownership, execution access grants no lifecycle authority, and
result handling must not expose provider internals. Prompts, responses and
request payloads are not acquisition metadata. Boundary errors are sanitized.
No security, authorization, lease or telemetry token is introduced.

### Compatibility classification

- ProviderRegistry class registration/lookup: **PRESERVE**;
- ProviderFactory construction: **PRESERVE**;
- Application ownership and binding: **PRESERVE**;
- ProviderManager: **PRESERVE / NOT PROMOTED AUTOMATICALLY**;
- ProviderLifecycleManager: **PRESERVE**;
- canonical ProviderHealth and ProviderMetrics contracts: **PRESERVE**;
- Router direct provider construction: **REJECT AS TARGET / DEPRECATE OR
  MIGRATE LATER**;
- `route() -> BaseProvider`: **MIGRATED / REJECTED AS TARGET**;
- Router name-only Health/Metrics: **COMPATIBILITY BEHAVIOR / NOT CANONICAL
  TARGET**;
- existing Router tests: **MIGRATED FOR D-017 TARGET / COMPATIBILITY RETAINED**;
- Application, Health/Metrics and lifecycle tests: **PRESERVE**;
- Failover and Load Balancer: **OUT OF SCOPE**.

### Implemented and tested architecture invariants

The committed Test-Delta proves that Router never becomes owner;
the target path does not directly construct providers; Registry remains a
definition catalog; acquisition returns already-composed, identity-bound and
lifecycle-eligible access; Router never generates identity or invokes lifecycle
transitions; invalid identity or ineligible runtime fails closed; sequential
borrows preserve instance identity; distinct runtimes do not share identity;
no direct-construction fallback occurs; raw provider access does not escape the
target operation; execution results grant no lifecycle authority; final release
remains with the owner; synchronous borrowing requires no general disposal API;
metadata excludes secrets; errors are sanitized; D-015 Application invariants
remain unchanged; and Failover, Load Balancer and Metrics behavior is not
expanded.

The Test-Delta Design Gate, post-implementation Architecture Gate and
Implementation Review are **PASS**. Recorded evidence is 25 targeted tests, 118
relevant regression tests and 119 full-regression tests, with +17 tests and zero
regressions from the previous 102-test baseline.

The post-closure correlation correction records 56 targeted tests, 110 relevant
regression tests and 123 full-regression tests, with +4 tests and zero
regressions from the previous 119-test baseline. Correction Architecture, Code
and Implementation Reviews are **PASS**. Ownership, lifecycle, final-release,
restricted-access, eager-result and security boundaries remain unchanged, and
no Health, Metrics, selection, Failover or Load Balancer architecture is
introduced.

### Explicitly deferred and non-decisions

No public acquisition API, compatibility adapter, exception hierarchy, retry
behavior, selection policy, Router canonical Health/Metrics composition,
Metrics recording, Failover, Load Balancer, disposal/deregistration API,
restart/reconstruction, replacement/hot swap/versioning, concurrent acquisition,
long-lived lease, lazy/streaming/async result contract, identity persistence or
global semantics, Observability, AIOps, Self-Healing, MCP, RAG, Agents or vendor
integration is selected or authorized. The committed internal acquisition/access
implementation does not authorize any of these deferred capabilities.

## ROUTER CANONICAL METRICS COMPOSITION

Capability status: **CLOSED / COMPLETE**.

Governance approval checkpoint:
`5bcd25200dcbf577dde0692d808cc00bdec7405c`.

Architecture Design: **COMPLETE / HUMAN APPROVED**.

Architecture Design Review: **PASS**.

Architecture Gate: **PASS**.

Architecture decision: **D-018 — COMMITTED / AUTHORITATIVE**.

Architecture checkpoint:
`8665eec146f563f7c48d5282ba851c171c9ae5be`.

Architecture incorporation: **COMPLETE**.

Test-Delta Design: **COMPLETE / HUMAN APPROVED**.

Test-Delta Design Review: **PASS**.

Test-Delta Gate: **PASS**.

Technical implementation: **COMPLETE** at
`a5375fc9903bdd97f776880bdd49216ca2d846e6`.

Post-Implementation Architecture Review: **PASS**.

Post-Implementation Architecture Gate: **PASS**.

Implementation Review: **PASS**.

### Current implementation fact

Bootstrap creates one mutable in-process `ProviderMetricsCollector` and injects
it into `ProviderRouter`. The authoritative `ProviderRouter.route()` path now
records canonical Metrics around the synchronous `ProviderRuntimeAccess.execute()`
seam using the exact acquired logical/runtime identity pair. It records exactly
one success or failure for each reached execution, including execution-only
failure latency, while acquisition failures record nothing.

`ProviderMetrics.total_tokens` now distinguishes unavailable usage (`None`)
from genuinely measured zero, and unavailable samples do not fabricate or erase
measured usage. Router passes unavailable token usage because the current result
contract exposes no genuine measurement. Metrics mutation remains fail-open and
D-017 ownership, lifecycle and final-release boundaries remain unchanged.

Recorded evidence is **33 targeted tests, 51 D-017 regression tests, 144
relevant regression tests and 145 full-regression tests**, with **+22 tests and
0 regressions**. py_compile, Ruff lint/format, Black, isort, pre-commit,
Post-Implementation Architecture Review and Implementation Review are **PASS**.

### Approved target architecture

`ProviderRouter.route()` is the recording-orchestration caller around the
authoritative synchronous `ProviderRuntimeAccess.execute()` seam.
`ProviderMetricsCollector` remains canonical mutation and aggregation
authority, and Router does not mutate `ProviderMetrics` state directly.

Every canonical record uses exactly the acquired correlation pair:

`(logical_provider_identity, runtime_instance_identity)`.

Router generates neither identity, reconstructs neither identity through
Registry and preserves the acquired pair without treating it as authorization.

The target execution flow is:

`owner-backed runtime acquisition`
→ validated restricted `ProviderRuntimeAccess`
→ read the acquired identity pair
→ monotonic timing begins immediately before `access.execute()`
→ synchronous provider execution returns or raises
→ monotonic timing ends immediately after that return or raise
→ classify one success or failure
→ best-effort canonical collector mutation with the exact pair
→ return the eager result or raise the existing sanitized execution failure.

### Request, outcome and latency semantics

One provider request is recorded exactly once only when execution reaches
`access.execute()`. Acquisition failure is not provider execution and records
no request or provider failure Metrics. Normal return records one request and
one success. An execution exception records one request, one failure and the
failed-execution latency. A Metrics-recording failure is not a provider outcome
and must not create a second request or failure.

Canonical latency measures only the synchronous `access.execute()` duration.
It includes failed execution duration and excludes acquisition, Metrics
mutation, Router compatibility Health, selection, Failover, Load Balancing,
telemetry/export and unrelated orchestration. It is execution latency, not
end-to-end Application latency. A minimal deterministic monotonic timing seam
equivalent to `time.perf_counter` is permitted for later authorized
implementation and testing; no general clock framework is approved.

### Token and Metrics-failure semantics

Token usage is unavailable/optional unless genuinely measured. Semantic
absence must remain distinguishable from measured zero. Fabricating zero,
estimating from prompt or response length, inspecting payloads for inferred
usage, provider-specific parsing, `BaseProvider` expansion and a new execution
result abstraction are prohibited. A future authorized implementation may make
the smallest Metrics-contract specialization needed for optional/nullable
token semantics.

Metrics recording is fail-open and best-effort relative to provider execution
truth. Successful execution plus recording failure returns the eager result
unchanged. Failed execution plus recording failure preserves the same sanitized
execution failure. Raw provider and Metrics errors are not exposed, and this
architecture introduces no logging, event, telemetry or export mechanism.

### Ownership, security and deferred boundaries

D-017 remains unchanged. The Application/runtime-composition scope remains
semantic owner and retains identity, lifecycle and final-release authority.
Router remains an operation-scoped synchronous borrower with restricted access,
no raw `BaseProvider`, no lifecycle or final-release authority and no Registry
fallback on the authoritative path. Metrics recording orchestration transfers
no runtime ownership.

Canonical Metrics may contain only the approved non-secret identity pair,
request/success/failure aggregates, execution latency, genuinely measured token
usage and non-secret update time. Prompts, responses, kwargs, credentials,
`ProviderSecret`, `ProviderRuntimeConfig`, raw exceptions, provider/binding
references, Application/Container references and lifecycle/final-release
authority must not enter Metrics.

Router canonical Health, Application Metrics, selection, Failover, Load
Balancing, retry/recovery, concurrent Metrics mutation, async or streaming
execution, disposal/deregistration, restart/reconstruction, replacement/hot
swap/versioning, telemetry/export, Observability, persistence/retention,
public multi-provider configuration, provider expansion, MCP/RAG/Agents and
AIOps/Self-Healing remain deferred and unapproved. Capability after **Router
Canonical Metrics Composition** is **Router Canonical Health**.

## ROUTER CANONICAL HEALTH — D-019

**Router Canonical Health** adopts the **Neutral Owner-Backed Operation-Scoped
Canonical Health Observation Boundary**. Architecture Design is **COMPLETE /
HUMAN APPROVED**, Architecture Design Review is **PASS**, Architecture Gate is
**PASS**, and architecture incorporation is **COMPLETE**. D-019 is the
**COMMITTED / AUTHORITATIVE** architecture decision identifier; the capability
has no OI, milestone, phase or capability identifier.

### Ownership and observation flow

The Application/runtime-composition scope remains semantic owner of the exact
validated `ProviderRuntimeBinding`, its provider runtime, lifecycle and final
release. While that owning scope is active and the runtime is validly
published, initialized/started as required and lifecycle-eligible, the owner
may mechanically supply a distinct neutral restricted Health observation
boundary. Router borrows that boundary for one synchronous point-in-time
operation and remains a non-owning observer/orchestrator.

The boundary captures the exact owner-bound runtime and its exact
`(logical_provider_identity, runtime_instance_identity)` pair. Logical identity
originates from the bound provider and runtime identity from the owner binding;
Router generates neither. `ProviderHealthMonitor` remains the canonical probe
orchestrator and probes that captured runtime. It returns an eager canonical
`ProviderHealth` carrying the same identity pair. Router validates and returns
the observation, after which observation access ends. The eager value may
outlive the operation but grants no provider, binding, ownership, lifecycle,
execution, disposal, release, selection, Failover or Load Balancing authority.

Router receives no raw `BaseProvider`, `ProviderRuntimeBinding`, Application,
Container or secret-bearing configuration. Registry remains a definition
catalog and is not runtime or identity reconstruction authority. Factory
remains construction-only and is not invoked by canonical Router Health.
ProviderManager remains non-owning and is not canonical observation authority.
ProviderLifecycleManager remains lifecycle delegation only. Existing
`ProviderRuntimeAccess` remains execution-only and is not expanded into a
Health facade. Final-release authority remains exclusively with the owning
runtime scope.

### Failure, lifecycle and information boundary

Before valid owner publication or required initialization/start, after
terminal shutdown, or while the owning scope is inactive, observation access
is unavailable. Lifecycle-ineligible access does not fabricate a Health
observation, and Health status itself grants no lifecycle eligibility.
Unavailable access fails closed through a sanitized boundary failure. Missing,
blank, malformed or mismatched identity and malformed observation results fail
closed. No acquisition failure falls back to Registry rediscovery, Factory or
direct provider construction. Provider probe exceptions retain existing
canonical sanitized `UNKNOWN` behavior rather than propagating raw exceptions;
no retry, failover or recovery side effect occurs.

`ProviderHealth` remains the canonical eager result. Permitted information is
limited to logical identity, opaque runtime identity, canonical outcome,
observation timestamp and latency, and sanitized non-secret diagnostics.
Prompts, responses, kwargs, credentials, `ProviderSecret`, secret-bearing
runtime configuration, raw exceptions, providers, bindings, Application and
Container internals are excluded. Runtime identity is correlation metadata,
not authorization. Same-name distinct runtimes remain distinguishable by the
exact identity pair.

### Preservation, compatibility and deferred scope

D-019 composes with and preserves D-017: semantic ownership, owner-backed
binding, operation-scoped execution borrowing, execution-only restricted
access, identity source, raw-provider containment, lifecycle and final-release
authority do not change. It also preserves D-018 unchanged: Router Metrics
orchestration, `ProviderMetricsCollector` mutation authority, exact
correlation, request/outcome recording, execution-only latency, optional token
semantics, measured-zero distinction, fail-open behavior and Metrics privacy
remain intact. Health performs no Metrics mutation, ranking, export or
reinterpretation. Application canonical readiness is unchanged.

The former Registry/direct-construction Router Health is
**COMPATIBILITY ONLY / REJECTED AS THE CANONICAL TARGET** and is not used by
canonical `ProviderRouter.health()`. Existing name-keyed Boolean Health is not
the canonical result; Boolean compatibility remains available through
`ProviderHealth.healthy`. Unrelated compatibility helpers remain outside the
canonical Health path.

Health caching/freshness/expiry/history/trends/persistence/retention,
background polling, asynchronous Health, `DEGRADED` redesign, multi-provider
aggregation, selection, capability-aware routing, Failover, fallback/failback,
Load Balancing, retry/recovery, Application Metrics, Observability/export,
disposal/reference clearing, restart/reconstruction, replacement/hot
swap/versioning, `BaseProvider` or execution-result expansion, public
multi-provider configuration, provider expansion, MCP/RAG/Agents and
AIOps/Self-Healing remain deferred and unapproved.

### Approved Test-Delta

Test-Delta Design is **COMPLETE / HUMAN APPROVED**, Test-Delta Design Review is
**PASS**, Test-Delta Gate is **PASS**, and Test-Delta governance incorporation
is **COMPLETE**.

The minimum executable contract requires new coverage for restricted Health
observation access, owner-backed exact-runtime acquisition, Router canonical
Health, exact-runtime/no-construction behavior, identity integrity, lifecycle
eligibility, boundary sanitization, Bootstrap observation composition and
same-owner-bound-runtime integration. A legacy Router Boolean Health assertion
must migrate only where it conflicts with the canonical D-019 surface.

Regression coverage preserves D-017 execution and restricted-access behavior,
`ProviderRuntimeBinding`, D-018 Router Metrics and collector behavior,
`ProviderHealth`, `ProviderHealthMonitor`, Application canonical readiness and
lifecycle, Registry, Factory, lifecycle management and relevant integration and
failure behavior. Health observation must not mutate D-018 Metrics. The
Test-Delta introduces no provider construction, Registry or Factory fallback,
`ProviderManager` acquisition authority, selection, Failover, Load Balancing,
retry/recovery or ownership/capability authority through its eager result.

The intended RED progression covers the restricted observation contract,
owner-backed exact binding and eligibility, a separate Router Health acquisition
dependency, eager canonical `ProviderHealth`, exact-runtime/no-construction,
identity and malformed-result failures, lifecycle eligibility, sanitized
boundary failures, absence of Metrics/selection/Failover side effects, Bootstrap
composition, owner-bound integration and compatibility migration where needed.
### Implemented current state

D-019 implementation is **COMPLETE** at technical checkpoint
`2b68bb2eb9d8af0137e97c1c70bc55b05193b419`.

The immutable `ProviderHealthAccess` is the restricted Health-only observation
boundary. Owner-side acquisition derives logical identity from the exact bound
provider, preserves runtime identity from the exact validated
`ProviderRuntimeBinding`, checks lifecycle eligibility before issuing access and
delegates the synchronous probe to `ProviderHealthMonitor`. Bootstrap composes
execution and Health acquisition from the same binding and owner-side
eligibility predicate, then injects the distinct Health acquirer into Router.

Canonical `ProviderRouter.health()` acquires one restricted access, performs one
synchronous observation, validates the canonical `ProviderHealth` structure and
exact logical/runtime identity pair, and returns the eager observation. It does
not enumerate Registry definitions, construct a provider, invoke Factory,
perform lifecycle operations, mutate Metrics, select, retry, recover, Failover
or Load Balance. Provider and binding references remain owner-side.

Post-Implementation Architecture Review and Gate are **PASS**. Code Review and
Implementation Review are **PASS**. Recorded evidence is **40 targeted, 20
D-017 regression, 29 D-018 regression, 55 Application Health regression, 155
relevant regression and 177 full-regression tests**, with **+32 tests and 0
regressions** from the previous 145-test baseline. Failures, skips, xfails and
errors were **0 / 0 / 0 / 0**. py_compile, Ruff lint/format, Black, isort,
pre-commit and the technical commit diff check are **PASS**. Tests executed
during this governance closure synchronization: **NONE**.

D-019 architecture semantics are unchanged. D-017 ownership, execution-only
access and borrowing remain preserved; D-018 Metrics composition remains
preserved and Health performs no Metrics mutation.

Architecture implementation status: **IMPLEMENTED / COMPLETE**.

Capability authoritative closure: **CLOSED / COMPLETE**.

D-020: **NONE**. No successor capability is approved.

Stored `origin/main` at the technical checkpoint is
`109652d5e01bf13b3b618d24428eeb59c98000d5`, with stored local divergence
**4 ahead / 0 behind**.

Remote synchronization: **NOT PERFORMED / NOT VERIFIED LIVE**.

Capability after **Router Canonical Health** remains **KHÔNG ĐỦ DỮ LIỆU**.
