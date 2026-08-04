# AI-Lab

Professional AI Engineering Workspace for Windows 11.

## Overview

AI-Lab is a standardized engineering workspace for developing AI applications and engineering automation systems.

The repository serves as the foundation for a practical AI engineering platform focused on building an **AI Drawing Review Platform** for civil engineering and transportation infrastructure, including:

* Bridges
* Roads
* Road tunnels
* Railway tunnels

The workspace is designed around:

* Python
* Docker
* Git & GitHub
* Windows 11
* WSL2
* Model Context Protocol (MCP)
* AI Assistants
* Large Language Models (LLMs)
* Engineering automation

The repository follows professional software engineering practices and is developed as part of the AI-Lab Engineering Course.

## Development Environment

* Windows 11 Pro
* Python 3.14
* Git
* GitHub
* Docker Desktop
* WSL2

## Workspace Structure

```text
AI-Lab/

├── cad/
├── compose/
├── config/
├── datasets/
├── docker/
├── docs/
├── logs/
├── mcp/
├── models/
├── projects/
├── prompts/
└── scripts/
```

## Engineering Direction

The AI-Lab workspace is being developed toward an engineering AI platform capable of supporting:

* AI-assisted drawing review
* Engineering document analysis
* CAD/BIM integration
* MCP-based engineering automation
* Multi-provider LLM integration
* Provider health monitoring
* Provider performance analysis
* Provider routing
* Load balancing
* Provider failover
* AI Assistant development

## Repository Development Status

Current development includes:

* ✅ Python engineering environment
* ✅ Git & GitHub engineering workflow
* ✅ Docker development environment
* ✅ Enterprise project architecture
* ✅ Configuration management
* ✅ Dependency injection
* ✅ Application lifecycle
* ✅ Logging framework
* ✅ Exception framework
* ✅ Event system
* ✅ Provider framework
* ✅ Provider lifecycle management
* ✅ Provider runtime metrics
* ✅ Provider telemetry
* ✅ Provider performance analysis
* ✅ Provider failover management
* ✅ Provider load balancing
* ✅ Provider routing
* 🔄 Repository standardization
* ⏳ MCP development
* ⏳ AI Drawing Review Platform
* ⏳ AI Assistant implementation

## Engineering Principles

The project follows these principles:

* Clean architecture
* Explicit interfaces and contracts
* Type-safe Python development
* Automated code quality
* Automated testing
* Reproducible development environments
* Version-controlled engineering workflows
* Modular provider architecture
* Observability and provider telemetry
* Fault tolerance and failover
* Extensible AI integration

## Quality Gates

Before committing changes, the project is validated with:

```powershell
uv run pytest -q
uv run ruff check .
uv run black --check .
uv run isort --check-only .
uv run mypy src
uv run pre-commit run --all-files
git diff --check
```

All quality gates should pass before changes are committed and pushed to GitHub.

## Git Repository

Remote repository:

```text
git@github.com:anhthtvgs-eng/ai-lab.git
```

Primary branch:

```text
main
```

The repository is maintained using a feature-oriented commit history and a controlled Git workflow.

---

Maintained as part of the AI-Lab Engineering Course.
