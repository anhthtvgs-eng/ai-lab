---
project: AI Engineering Enterprise Platform
document_version: 1.0
updated: 2026-08-07
status: Official inheritance baseline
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
