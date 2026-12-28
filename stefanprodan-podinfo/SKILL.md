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

Use this skill when the task involves: cuelang, e2e-testing, gitops, golang, helm, kubernetes, kustomize, microservice.

- Source code: cloned on demand (`ensure_repo(skill)`); licence file(s): see source
- Original README: `README_source.md`

## Summary from README
# podinfo [](https://github.com/stefanprodan/podinfo/blob/master/.github/workflows/e2e.yml) [](https://github.com/stefanprodan/podinfo/blob/master/.github/workflows/test.yml) [](https://github.com/stefanprodan/podinfo/blob/master/.github/workflows/cve-scan.yml) [](https://hub.docker.com/r/stefanprodan/podinfo) [](https://github.com/stefanprodan/podinfo/attestations) [](https://deepwiki.com/stefanprodan/podinfo) Podinfo is a tiny web application made with Go that showcases best practices of running microservices in Kubernetes. Podinfo is used by CNCF projects like [Flux](https://github.com/fluxcd/flux2) and [Flagger](https://github.com/fluxcd/flagger) for end-to-end testing and workshops. ### Features * [HTTP and gRPC API](docs/api.md) for testing clients, proxies and service meshes: echo, headers, status codes, delays, chunked responses and WebSockets * [CLI](docs/podcli.md) with health checks for HTTP, TCP, TLS certificates, WebSocket and gRPC, and steady echo traffic over HTTP and gRPC * Chaining of instances over HTTP and gRPC, each one calls its backends and passes on the trace context, to simulate [microservices](docs/microservices.md) * Health checks (readiness and liveness) * Graceful shutdown on interrupt signals * File watcher for secrets and configmaps * Instrumented with Prometheus and [OpenTelemetry](docs/opentelemetry.md) (traces, metrics and logs over OTLP) * Structured logging with zap * 12-factor app with viper * Fault injection (random errors and [...]
