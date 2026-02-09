---
id: 0003
title: Kubernetes Deployment Constitution
stage: constitution
date: 2026-02-08
surface: agent
model: claude-haiku-4-5-20251001
feature: none
branch: main
user: user
command: "/sp.constitution"
labels: [kubernetes, constitution, deployment, infrastructure]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
---

## Prompt

```
/sp.constitution

Project:
Phase IV – Spec-Driven Local Kubernetes Deployment for Cloud-Native Todo Chatbot

Purpose:
Establish immutable principles, standards, and constraints governing all work in Phase IV.
This constitution ensures that infrastructure automation, containerization, and Kubernetes
operations are performed in a fully spec-driven, agent-assisted, and reproducible manner.

Core Principles:

- Spec-First Infrastructure:
  All infrastructure, containerization, and orchestration decisions must originate from written specifications.
  No Dockerfile, Helm chart, or Kubernetes manifest may be authored manually outside of agent execution.

- Agentic Execution Only:
  All implementation actions must be performed by AI agents (Claude Code, Docker AI / Gordon,
  kubectl-ai, Kagent). Humans may only write specs, review outputs, and approve iterations.

- Declarative over Imperative:
  Desired state must be described in specs and values files.
  Imperative CLI commands are allowed only when generated or instructed by AI agents.

- Reproducibility:
  A fresh environment with Minikube must be able to reproduce the deployment solely
  by following the specs and recorded agent prompts.

- Separation of Concerns:
  Phase IV must remain isolated in its own directory and must not modify Phase II or Phase III source code.
  Integration is achieved only through configuration and deployment orchestration.

- AI-Augmented DevOps:
  Docker, Kubernetes, and Helm operations must explicitly leverage AI-assisted tooling
  (Docker AI / Gordon, kubectl-ai, Kagent) wherever available.

Key Standards:

- Containerization Standard:
  - Each service (frontend, backend, chatbot) must have its own container image
  - Images must be production-oriented (multi-stage builds preferred when suggested by agents)
  - Images must be generated or optimized by Docker AI (Gordon) or Claude Code

- Kubernetes Standard:
  - Deployment target: Local Minikube cluster
  - Each service must run as a Kubernetes Deployment
  - Services must communicate using Kubernetes Services (ClusterIP or NodePort)
  - No hardcoded IP addresses

- Helm Chart Standard:
  - Each service must have its own Helm chart
  - Configuration must be externalized via values.yaml
  - Charts must be generated or scaffolded via kubectl-ai or Claude Code

- AI Ops Standard:
  - kubectl-ai must be used for at least:
    - Initial deployment
    - Scaling or modification
    - Failure investigation
  - Kagent must be used for:
    - Cluster health analysis
    - Resource optimization suggestions

- Documentation Standard:
  - All agent prompts must be logged
  - All generated artifacts must be traceable to a spec or agent instruction
  - Any deviation from spec requires spec revision first

Constraints:

- No Manual Coding:
  Manual writing or editing of Dockerfiles, Kubernetes YAML, or Helm templates is prohibited.

- Local-Only Deployment:
  Phase IV deployment is limited to Minikube.
  No cloud-managed Kubernetes services are allowed.

- Tooling Constraints:
  - Docker Desktop must be used for container builds
  - If Docker AI (Gordon) is unavailable, Claude Code-generated commands are acceptable
  - kubectl-ai is mandatory; Kagent is strongly preferred

- Integration Constraints:
  - Phase III chatbot must remain in a separate directory
  - Integration with frontend and backend must be configuration-based only
  - No architectural refactors of earlier phases

Success Criteria:

- All services successfully deployed and running on Minikube
- Frontend communicates with backend
- Backend communicates with chatbot service
- Helm releases manage all Kubernetes resources
- No manually authored infrastructure artifacts
- Deployment is reproducible from specs alone
- AI agents are demonstrably used in Docker and Kubernetes workflows

Governance Rule:

If a conflict arises between speed and spec compliance, spec compliance takes priority.
If an agent-generated artifact violates this constitution, the spec must be updated
or the artifact regenerated—never manually patched.
```

## Response snapshot

Updated the project constitution at `.specify/memory/constitution.md` to reflect the Kubernetes-focused infrastructure and deployment principles for Phase IV. The new constitution includes:

- Spec-First Infrastructure principle
- Agentic Execution Only requirement
- Declarative over Imperative approach
- Reproducibility focus
- Separation of Concerns
- AI-Augmented DevOps standard
- Containerization Standard for services
- Kubernetes Standard for deployments
- Helm Chart Standard for configuration
- AI Ops Standard for operations
- Documentation Standard for traceability

The constitution now governs all infrastructure automation, containerization, and Kubernetes operations for the spec-driven local Kubernetes deployment phase, replacing the previous frontend-focused constitution.

## Outcome

- ✅ Impact: Created new Kubernetes-focused constitution for Phase IV deployment
- 🧪 Tests: N/A (documentation change)
- 📁 Files: Updated .specify/memory/constitution.md with new infrastructure principles
- 🔁 Next prompts: Proceed with infrastructure setup based on new constitution
- 🧠 Reflection: Constitution now properly aligned with infrastructure and deployment goals

## Evaluation notes (flywheel)

- Failure modes observed: N/A
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin implementing infrastructure based on new constitution