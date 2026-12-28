---
name: stefanprodan-podinfo
description: Go microservice template for Kubernetes
source: https://github.com/stefanprodan/podinfo
license: Apache-2.0
stars: 6070
language: Go
topics: cuelang, e2e-testing, gitops, golang, helm, kubernetes, kustomize, microservice
saved: 2026-12-28
---

# stefanprodan/podinfo

## When to use
Use this skill when the task involves:
- Testing or deploying Go microservices designed for Kubernetes.
- Working with GitOps workflows, Helm charts, or Kustomize manifests.
- Simulating microservice interactions, HTTP/gRPC APIs, health checks, or fault injection.
- End-to-end testing scenarios involving service meshes, OpenTelemetry, or Prometheus metrics.

## How to use
The skill includes simulation and interaction helpers. Use the existing Python script to interact with or test the service behavior:

```bash
# Run the podinfo simulator / helper script
python3 podinfo_sim.py
```

To work with the underlying Go source or container manifests (once cloned via `ensure_repo`):
- Review API endpoints and CLI documentation in `docs/` within the source repository.
- Inspect Helm charts and Kubernetes manifests for deployment patterns.

## Limitations
- This skill provides a reference template and testing utility; it requires a Kubernetes cluster or local container environment (such as Kind or Minikube) for full end-to-end GitOps and mesh testing.
- Heavy load testing or complex fault-injection orchestration should be run within isolated sandbox environments.