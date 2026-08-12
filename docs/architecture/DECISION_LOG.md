---
project: AI Engineering Enterprise Platform
document_version: 1.8
updated: 2026-08-12
status: Official governance record
---

# DECISION LOG

## CONFIRMED DECISIONS
- D-001: Roadmap = milestone/order/scope; Repository = implementation; Test/CI = quality/regression; Git = stable checkpoint/history; Architecture Baseline/ADR = boundaries/direction.
- D-002: Provider abstraction is independent from vendor SDK/model implementation.
- D-003: Provider, Model, Capability, Endpoint and Credential are distinct concepts.
- D-004: Definition describes → Registry discovers → Factory creates → Lifecycle manages → Health observes → Metrics measures → Router orchestrates.
- D-005: Router and Load Balancer are separate responsibilities.
- D-006: Failover is a resilience mechanism, not a normal routing strategy.
- D-007: Health and Performance are separate dimensions.
- D-008: Secrets must not leak to domain/application/logs/events/shared metadata.
- D-009: Testing → Observability → Diagnostics/RCA → Recommendation → Human Approval → Controlled Automation → Self-Healing.
- D-010: Repository Markdown is operational documentation; Word/chat is historical evidence, not long-term Source of Truth.
- D-011: Do not create a new chat for each small technical operation. Split a conversation only when there is an independent scope, deliverable, approved milestone/capability or architectural/technical responsibility boundary. Chat is execution context and historical evidence, not implementation Source of Truth. Before moving to a new chat, synchronize the authoritative Project Sources and confirm the repository/Git checkpoint. When a new chat is appropriate, the assistant must state the boundary reason, propose the chat name and provide the bootstrap/handover prompt.
- D-012: OI-001 adopts **Option A1 — Application Runtime-Scope Ownership with Router Deferral**. The composed Application runtime scope is semantic owner of the Application-path provider instance; Factory construction, Container service retention, ProviderManager catalog/lookup retention and ProviderLifecycleManager lifecycle delegation are distinct from lifetime ownership. `Provider.shutdown()` terminates the current instance lifecycle, and the same instance is not restartable without a future Roadmap decision; Application-object restart and new-runtime-scope reconstruction remain undecided. `Application.stop()` is distinct from complete reference disposal, whose authority belongs to the Application runtime scope without an approved concrete API. Router remains an orchestrator rather than owner, general lifecycle authority or final-release authority; its current direct construction is an implementation fact, while concrete acquisition/execution semantics are deferred to a later explicitly approved Roadmap step. Runtime lifetime remains separate from Registry registration, and OI-001 approves no general deregistration, duplicate, replacement, hot-swap or versioning policy.
- D-013: **Provider Runtime Health & Metrics Architecture Definition** is the
  approved capability immediately after OI-001, without a Milestone/OI
  identifier. It defines the Health and Metrics contract and responsibility
  boundary before any future Router/Failover decision, preserving `Lifecycle
  manages → Health observes → Metrics measures → Router orchestrates`.
  Governance incorporation, repository audit/analysis, architecture design and
  test-delta design are authorized in that order. Production implementation
  requires separate human authorization. This decision does not approve
  Router/Failover work, OI-002 numbering or any capability after this step.
- D-014: Provider Runtime Health & Metrics adopts **Option B — Canonical
  Health/Metrics contracts with deferred concrete integration/composition**.
  Health is a timestamped point-in-time runtime-operability observation with
  `HEALTHY`, `UNHEALTHY` or `UNKNOWN` outcome; it is distinct from lifecycle
  state, readiness policy and accumulated performance. Health-check latency is
  observation metadata, not ordinary request-performance latency. Metrics are
  accumulated request/performance measurements whose recording and aggregation
  belong to `ProviderMetricsCollector`. Both logical provider identity and
  runtime-instance identity are required for correlation so same-name terminal
  instances are not silently merged, while the concrete identity mechanism is
  deferred. `ProviderHealthMonitor` owns Health-observation orchestration;
  `ProviderLifecycleManager` remains lifecycle-delegation authority; and the
  Application retains OI-001 runtime-scope ownership. Boolean and name-keyed
  interfaces may remain compatibility projections during a future authorized
  migration. Concrete Application/Router composition, Router
  acquisition/execution, Router/Failover work and production implementation
  are not authorized by this decision. Health/Metrics data and diagnostics
  must exclude secrets and sensitive payloads and must be sanitized. D-014 is
  clarified by the **runtime-scope-bound, externally propagated opaque
  runtime-instance identity** contract: the Application runtime scope is the
  semantic binding authority; binding occurs after construction and before
  composition exposure, runtime registration or Health/Metrics observation;
  identity is immutable and non-recyclable for the terminal instance lifetime;
  and every new concrete instance receives a distinct identity. Mechanical
  binding does not transfer semantic authority to composition, Factory,
  reference holders, lifecycle, Health or Metrics components.
  `ProviderHealthMonitor`, `ProviderHealth`, `ProviderMetrics` and
  `ProviderMetricsCollector` consume or carry already-bound identity, using
  `(logical_provider_identity, runtime_instance_identity)` as the canonical
  semantic correlation key. Same-name instances must not be merged. Name-only
  compatibility is valid only in a guaranteed single-instance scope and must
  fail explicitly when ambiguous. Deterministic opaque fake identities are
  permitted for contract testing. No concrete identity encoding, generator,
  API, exception type, persistence, restart or Router-side binding mechanism
  is approved by this clarification.
- D-015: **Application Runtime Identity Binding & Canonical Health
  Composition** adopts an immutable external `ProviderRuntimeBinding` created
  by Application composition after Factory construction and before runtime
  registration, exposure or canonical Health observation. The Application
  runtime scope remains semantic owner and identity-binding authority;
  composition performs mechanical binding; Factory remains construction-only;
  reference holders remain non-owning; and `ProviderHealthMonitor` consumes
  the already-bound provider and identity without generating or discovering
  identity. The same provider object is referenced by the binding, Container,
  `ProviderManager` and `ProviderLifecycleManager`. Application readiness is
  authoritative from canonical `ProviderHealth`: at least one binding must
  exist and every observation must be `HEALTHY`; `UNHEALTHY`, `UNKNOWN`, empty
  composition and missing/invalid identity fail closed. Boolean Health remains
  compatibility behavior. The semantic identity contract remains an opaque
  immutable string. UUID4 rendered through that opaque carrier is approved
  only as the default mechanical generator for the current Application-path
  implementation; consumers must not depend on UUID semantics, and this
  creates no platform-wide type, authorization, persistence, global,
  cross-process, reconstructed-scope or Router-side identity contract.
  Identity and Health remain non-secret, sanitized correlation data. Metrics,
  Router/Failover, restart, disposal/deregistration, replacement, Health
  freshness/liveness/history, telemetry, Observability/AIOps/Self-Healing and
  other Roadmap-deferred matters remain outside scope. Architecture Design is
  approved and its Gate is PASS; Test-Delta Design and implementation remain
  separately controlled. D-015 is clarified so Application composition must
  construct the complete local candidate `ProviderRuntimeBinding` set and
  validate non-empty identities plus identity uniqueness within that
  Application runtime scope before any `ProviderManager` registration,
  `ProviderLifecycleManager` registration, Container provider/binding exposure
  or canonical Health composition. Only a fully valid candidate set may be
  published. Validation failure aborts composition with no provider/binding
  exposure, manager registration side effect or Health observation. This is
  mechanical enforcement by composition and does not transfer semantic
  identity authority, provider ownership, lifecycle authority or readiness
  authority from the Application runtime scope. No new long-lived manager,
  Registry or service and no multi-provider capability is approved; a local
  pure validation operation and synthetic two-binding validation test are
  permitted solely to enforce the runtime-scope invariant. Explicit validation
  remains required with UUID4. Exact exception/API/internal collection details
  and disposal of constructed but unexposed candidates remain deferred.
- D-016: **Router Runtime Acquisition & Execution Ownership Definition** is
  approved as the next Roadmap capability after the synchronized closure of
  Application Runtime Identity Binding & Canonical Health Composition at
  `2c608cb269403121d02c45108024d13a13fdeca0`. This is a governance sequencing
  and authorization decision only. The capability will define Router runtime
  acquisition versus construction, semantic ownership, lifecycle and
  final-release authority, runtime-instance identity availability,
  initialization/start eligibility, route/execution result borrowing and
  lifetime, unavailable-runtime failure behavior and non-secret acquisition
  boundaries. Router remains an orchestrator and does not automatically become
  Application-path semantic owner, general provider owner, lifecycle authority,
  final-release authority or identity authority. Current Router direct
  construction remains a repository implementation fact, not approved target
  architecture. No borrowing model, separately managed runtime scope, API,
  identity-binding mechanism or compatibility treatment is selected. Router
  rewrite and production wiring, canonical Router Health/Metrics, Application
  Metrics, selection, Failover, Load Balancing, retry redesign,
  disposal/deregistration, restart/reconstruction, replacement/hot swap,
  Observability/telemetry, AIOps/Self-Healing, MCP/RAG/Agents, provider
  expansion and persistent/global identity semantics remain deferred. The
  capability has no OI or milestone identifier. Architecture Design is not
  started and requires separate human authorization; Test-Delta Design and
  implementation are not authorized.
- D-017: **Neutral Router Runtime Acquisition with Operation-Scoped
  Borrowing** selects Option D1 for Router runtime acquisition and execution
  ownership. The semantic owner remains the runtime-composition scope that
  constructs, identity-binds, registers and lifecycle-manages the provider;
  for the current path this is the Application runtime scope. A neutral
  acquisition boundary exposes already-composed, already-identity-bound and
  lifecycle-eligible restricted execution access without making Router depend
  directly on Application internals. Router remains an orchestrator and
  operation-scoped borrower for one synchronous execution; it does not own the
  runtime, generate or replace identity, invoke lifecycle transitions, transfer
  ownership or perform final release. The semantic acquisition result carries
  logical identity, opaque runtime-instance identity, restricted execution
  access and established lifecycle eligibility, without selecting a concrete
  API. The borrowed runtime reference remains internal to the operation and is
  dropped at completion. The target returns an eager execution value; current
  `route() -> BaseProvider` must migrate and direct Router construction is
  rejected as target, with no direct-construction fallback after acquisition
  failure. `ProviderRegistry` remains a definition catalog;
  `ProviderManager` remains non-owning and is not automatically acquisition
  authority. Final release remains with the owning scope, so synchronous
  borrowing requires no general disposal mechanism. Acquisition fails closed
  for unavailable, terminal, uninitialized, unstarted, inactive-scope or
  missing/blank/mismatched-identity candidates, and boundary errors are
  sanitized. Acquisition metadata excludes credentials, secret-bearing
  configuration and request content; identity is correlation metadata rather
  than authorization. Router canonical Health/Metrics, selection, Failover,
  Load Balancer, disposal/deregistration, restart/reconstruction, replacement,
  long-lived or concurrent leases, lazy/streaming/async result lifetime,
  Observability/AIOps/Self-Healing, MCP/RAG/Agents and vendor integration remain
  deferred. This decision defines no class, protocol, method signature,
  exception hierarchy, compatibility adapter or implementation authorization.
  D-016 remains the distinct governance sequencing and authorization decision.
- D-018: **Router Canonical Metrics Composition** adopts direct
  Router-to-canonical-collector recording orchestration.
  `ProviderRouter.route()` orchestrates recording around the authoritative
  synchronous `ProviderRuntimeAccess.execute()` seam, while
  `ProviderMetricsCollector` remains canonical mutation and aggregation
  authority. Every canonical record uses the exact acquired
  `(logical_provider_identity, runtime_instance_identity)` pair; Router
  generates neither identity and performs no Registry reconstruction. One
  provider request is counted exactly once only when execution reaches
  `execute()`: acquisition failure records no request or provider failure,
  normal return records one success, and an execution exception records one
  failure. Execution latency spans only the synchronous `execute()` call,
  including its failure duration, and excludes acquisition, Metrics mutation
  and unrelated Router orchestration. A minimal deterministic monotonic timing
  seam equivalent to `time.perf_counter` is permitted for later authorized
  implementation and testing. Token usage remains unavailable/optional unless
  genuinely measured; absence must remain distinguishable from measured zero,
  and fabricated zero is prohibited. This decision approves no token
  estimation, provider-specific parsing, `BaseProvider` expansion or new
  execution-result abstraction. Metrics recording is fail-open relative to
  provider execution truth: a recording failure neither overwrites a
  successful eager result nor replaces an existing sanitized execution
  failure, exposes no raw exception and creates no second request/failure.
  Canonical Metrics contain only approved non-secret correlation,
  measurement and update-time values; prompts, responses, kwargs, credentials,
  secret-bearing configuration, raw provider/Metrics exceptions, provider or
  binding references, Application/Container references and lifecycle or
  final-release authority are excluded. D-017 ownership, lifecycle, identity,
  restricted-access, operation-scoped borrowing, eager-result and sanitized
  failure boundaries remain unchanged. Router canonical Health, Application
  Metrics, selection, Failover, Load Balancing, retry/recovery, concurrent or
  async/streaming execution, disposal/restart/reconstruction, telemetry/export,
  Observability, persistence/retention, public multi-provider configuration,
  provider expansion, MCP/RAG/Agents and AIOps/Self-Healing remain deferred.
  Architecture Design is Human Approved; Architecture Design Review and
  Architecture Gate are PASS. Test-Delta Design and implementation remain
  separately controlled and are not authorized by this decision.
- D-019: **Router Canonical Health** adopts the **Neutral Owner-Backed
  Operation-Scoped Canonical Health Observation Boundary**. The owning
  Application/runtime-composition scope retains the exact validated runtime
  binding, semantic ownership, lifecycle and final-release authority. It may
  supply Router only a distinct neutral restricted synchronous point-in-time
  Health observation boundary for the exact lifecycle-eligible owner-bound
  runtime. Router remains a non-owning operation-scoped observer/orchestrator,
  receives no raw provider, binding, Application or Container internals, and
  gains no execution, lifecycle, disposal, release, selection, Failover or Load
  Balancing authority. Logical identity comes from the exact bound provider and
  runtime identity from the exact owner binding; Router generates neither.
  `ProviderHealthMonitor` remains canonical probe orchestrator and returns an
  eager `ProviderHealth` preserving that identity pair. Missing, blank,
  malformed or mismatched identity, malformed results, unavailable access and
  lifecycle-ineligible runtime fail closed without Registry, Factory or direct
  construction fallback. Provider probe exceptions retain existing sanitized
  canonical `UNKNOWN` semantics. Registry remains definition-only, Factory
  construction-only, ProviderManager non-owning, ProviderLifecycleManager
  lifecycle-delegation-only, and `ProviderRuntimeAccess` execution-only. The
  eager result grants no ownership or lifecycle authority, and final release
  remains exclusively with the owning runtime scope. Approved Health data is
  limited to the exact correlation identities, canonical outcome, observation
  timestamp/latency and sanitized non-secret diagnostics; secrets, sensitive
  payloads, raw exceptions and provider/composition references are excluded,
  and runtime identity is not authorization. D-017 ownership and borrowing,
  D-018 Metrics composition and Application readiness remain unchanged.
  Registry/direct-construction Router Health and name-keyed Boolean Health are
  compatibility-only, not the canonical target. Caching/freshness/history,
  polling/async/persistence, `DEGRADED`, aggregation, selection, Failover/Load
  Balancing/retry, Observability/export, lifecycle recovery/disposal/restart,
  replacement, contract/provider expansion, public multi-provider scope,
  MCP/RAG/Agents and AIOps/Self-Healing remain deferred. Architecture Design is
  complete, Architecture Design Review and Gate are PASS; Test-Delta Design,
  implementation and any successor capability are not authorized.

## PROPOSED / NOT APPROVED
Any proposed roadmap expansion, future module list or new numbering without explicit approval remains non-authoritative.
