# ADR-001 — Provider Contract & Lifecycle Model

* Status: Proposed

* Date: 2026-08-03

* Phase: P0 — Provider Framework Architecture Review

## Context

The Provider Framework currently separates provider identity and invocation from lifecycle management.

`BaseProvider` currently defines:

* provider\_name

* provider\_type

* initialize()

* shutdown()

* health\_check()

* generate()

`ProviderLifecycle` currently defines:

* initialize()

* start()

* stop()

* shutdown()

* health\_check()

`MockProvider` currently implements both `BaseProvider` and `ProviderLifecycle`.

This creates overlapping lifecycle and health contracts.

The Provider Framework is intended to support multiple provider classes including hosted LLM providers, local LLM providers, embedding providers, vision providers, MCP-related providers, and future AI service integrations.

The architecture must therefore avoid unnecessary coupling and prevent the base provider contract from becoming a large, provider-specific abstraction.

## Decision Drivers

The decision must optimize for:

1\. Clear provider abstraction.

2\. Separation of concerns.

3\. Lifecycle independence.

4\. Testability.

5\. Extensibility.

6\. Provider implementation independence.

7\. Compatibility with routing, failover, health monitoring, telemetry, workflow, plugin, MCP and RAG layers.

8\. Long-term maintainability.

9\. Suitability for engineering workloads in transportation infrastructure.

10\. Avoidance of unnecessary technical debt.

## Current Architecture

```text

BaseProvider

&#x20;   |

&#x20;   +-- provider\_name

&#x20;   +-- provider\_type

&#x20;   +-- initialize()

&#x20;   +-- shutdown()

&#x20;   +-- health\_check()

&#x20;   +-- generate()

ProviderLifecycle

&#x20;   |

&#x20;   +-- initialize()

&#x20;   +-- start()

&#x20;   +-- stop()

&#x20;   +-- shutdown()

&#x20;   +-- health\_check()

MockProvider

&#x20;   |

&#x20;   +-- BaseProvider

&#x20;   +-- ProviderLifecycle

```

## Options Considered

### Option A — Keep lifecycle methods inside BaseProvider

`BaseProvider` would contain:

* initialize()

* start()

* stop()

* shutdown()

* health\_check()

* generate()

Rejected because the base contract becomes responsible for both provider invocation and runtime lifecycle orchestration.

This increases coupling and forces providers that do not require the same lifecycle semantics to implement unnecessary methods.

### Option B — Keep BaseProvider and ProviderLifecycle as separate contracts

`BaseProvider` remains responsible for provider identity and core provider operations.

`ProviderLifecycle` remains responsible for lifecycle operations.

Providers may implement both contracts when lifecycle management is required.

Accepted as the architectural direction.

### Option C — Replace ProviderLifecycle with provider-specific lifecycle implementations

Each provider would define its own lifecycle abstraction.

Rejected because this would make lifecycle orchestration inconsistent across providers and increase complexity in the lifecycle manager, health monitoring and routing layers.

## Decision

**The Provider Framework will retain two separate abstractions:**

1\. `BaseProvider` — provider capability and invocation contract.

2\. `ProviderLifecycle` — optional lifecycle contract.

`BaseProvider` MUST NOT become responsible for the complete runtime lifecycle of every provider.

Lifecycle management remains an independent concern.

Providers that require lifecycle management MAY implement `ProviderLifecycle`.

Providers that do not require explicit lifecycle orchestration SHOULD implement only the capabilities required by their provider contract.

## Contract Responsibilities

### BaseProvider

`BaseProvider` is responsible for:

* provider identity;

* provider classification;

* provider initialization capability;

* provider shutdown capability;

* provider health capability;

* provider generation/invocation capability.

### ProviderLifecycle

`ProviderLifecycle` is responsible for:

* initialization;

* starting;

* stopping;

* shutdown;

* lifecycle-oriented health checking.

### ProviderLifecycleManager

`ProviderLifecycleManager` is responsible for orchestration of lifecycle operations across registered lifecycle-capable providers.

It MUST NOT contain provider-specific implementation logic.

## Provider State Model

The canonical provider runtime state model is:

```text

CREATED

&#x20;  |

&#x20;  v

INITIALIZING

&#x20;  |

&#x20;  v

READY

&#x20;  |

&#x20;  v

RUNNING

&#x20;  |

&#x20;  v

STOPPING

&#x20;  |

&#x20;  v

STOPPED

Any unrecoverable lifecycle failure MAY transition the provider to:

FAILED

```

The state model is implementation-specific to providers that expose lifecycle state and is not required to be embedded directly into `BaseProvider`.

## Health Model

Health monitoring is treated as an operational concern.

`ProviderHealthMonitor` may invoke `health\_check()` on a provider and convert the result into a `ProviderHealth` observation.

Health information may subsequently be consumed by:

* routing;

* failover;

* load balancing;

* telemetry;

* observability;

* operational diagnostics.

## Routing and Failover Compatibility

The contract separation MUST remain compatible with:

```text

ProviderRegistry

&#x20;      |

&#x20;      v

ProviderRouter

&#x20;      |

&#x20;      +--> ProviderHealthMonitor

&#x20;      |

&#x20;      +--> ProviderFailoverManager

&#x20;      |

&#x20;      +--> ProviderMetricsCollector

&#x20;      |

&#x20;      +--> ProviderLoadBalancer

&#x20;      |

&#x20;      v

Provider

```

The router MUST NOT depend on provider-specific lifecycle implementations.

## Testing Implications

The architecture MUST support independent testing of:

* provider contracts;

* lifecycle behavior;

* provider state transitions;

* health monitoring;

* routing;

* failover;

* metrics;

* load balancing.

A Mock Provider remains the canonical test implementation for the Provider Framework during P0.

## Consequences

### Positive

* Clear separation between provider capability and lifecycle.

* Reduced coupling.

* Easier provider substitution.

* Easier unit testing.

* Better compatibility with hosted and local AI providers.

* Better compatibility with MCP, RAG and workflow integrations.

* Better long-term extensibility.

### Negative

* The framework has multiple contracts instead of one unified interface.

* Lifecycle-aware providers require additional implementation.

* Contract boundaries must be documented carefully.

These costs are accepted because they reduce architectural coupling.

## Compatibility with Engineering Workloads

The architecture is intended to support future AI workloads including:

* transportation infrastructure engineering;

* road design;

* bridge engineering;

* tunnel engineering;

* railway infrastructure;

* drawing review;

* engineering document analysis;

* RAG-based technical knowledge retrieval;

* CAD/BIM integration;

* AutoCAD/Revit MCP integrations;

* engineering workflow automation.

Provider implementations must remain independent from these domain workflows.

## Architectural Rule

> **Provider capability, provider lifecycle, provider routing, provider health, provider telemetry and domain workflows MUST remain separate architectural concerns.**

This rule is mandatory for subsequent Provider Framework ADRs.

## Implementation Guidance

The current implementation is accepted as the P0 baseline.

No broad refactoring is required during ADR creation.

Any implementation changes MUST be justified by a subsequent ADR or explicit implementation task.

## Related Components

* `BaseProvider`

* `ProviderLifecycle`

* `ProviderLifecycleProvider`

* `ProviderLifecycleManager`

* `ProviderState`

* `ProviderHealth`

* `ProviderHealthMonitor`

* `ProviderRegistry`

* `ProviderRouter`

* `ProviderFailoverManager`

* `ProviderMetricsCollector`

* `ProviderLoadBalancer`

* `MockProvider`

## Status

**Proposed**

ADR-001 will become **Accepted** only after architecture review and baseline verification.

## Next ADR

`ADR-002 — Provider Registry & Factory Model`
