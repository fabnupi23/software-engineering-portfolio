# Portfolio architecture

Each project is an independent repository with its own CI pipeline, Docker setup and
documentation. Every project shares the same engineering baseline:

| Practice | Standard |
|----------|----------|
| Layout | Layered architecture: routers/API → services → persistence; app factory with injected dependencies; external providers (such as LLMs) behind small interfaces with offline test doubles |
| Configuration | Environment variables only; `.env.example` with placeholders; `.env` git-ignored |
| Quality | Python: Ruff and mypy strict. TypeScript: type-aware ESLint, Prettier and strict `tsc` |
| Testing | pytest / Vitest; integration tests against real services in CI; coverage gate; Playwright end-to-end tests for web apps |
| Security | Dependency audit (pip-audit / npm audit), no secrets in the repository, non-root containers |
| Delivery | Multi-stage Dockerfile, docker compose, GitHub Actions |
| Documentation | README with architecture diagrams (Mermaid), API docs, CHANGELOG, MIT license |

## Project architectures

- **APIForge**: see [docs/architecture.md](https://github.com/fabnupi23/apiforge/blob/main/docs/architecture.md).
- **AuthForge**: see [docs/architecture.md](https://github.com/fabnupi23/authforge/blob/main/docs/architecture.md).
- **RAG Document Assistant**: see [docs/architecture.md](https://github.com/fabnupi23/rag-document-assistant/blob/main/docs/architecture.md).
- **DataFlow Engine**: see [docs/architecture.md](https://github.com/fabnupi23/dataflow-engine/blob/main/docs/architecture.md).
- **DevFlow**: see [docs/architecture.md](https://github.com/fabnupi23/devflow/blob/main/docs/architecture.md).
- **API Sentinel**: see [docs/architecture.md](https://github.com/fabnupi23/api-sentinel/blob/main/docs/architecture.md).
- **CommerceX**: see [docs/architecture.md](https://github.com/fabnupi23/commerce-x/blob/main/docs/architecture.md).
- **NexusChat**: see [docs/architecture.md](https://github.com/fabnupi23/nexus-chat/blob/main/docs/architecture.md).
- **InsightBI**: see [docs/architecture.md](https://github.com/fabnupi23/insight-bi/blob/main/docs/architecture.md) and [docs/data-quality.md](https://github.com/fabnupi23/insight-bi/blob/main/docs/data-quality.md).
- **EduTrack**: see [docs/architecture.md](https://github.com/fabnupi23/edu-track/blob/main/docs/architecture.md) and [docs/grading.md](https://github.com/fabnupi23/edu-track/blob/main/docs/grading.md).
- **VisionAI**: see [docs/architecture.md](https://github.com/fabnupi23/vision-ai/blob/main/docs/architecture.md) and [docs/evaluation.md](https://github.com/fabnupi23/vision-ai/blob/main/docs/evaluation.md).
- **Industrial Anomaly Detector**: see [docs/architecture.md](https://github.com/fabnupi23/industrial-anomaly-detector/blob/main/docs/architecture.md) and [docs/methodology.md](https://github.com/fabnupi23/industrial-anomaly-detector/blob/main/docs/methodology.md).
