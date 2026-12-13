# Software Engineering Portfolio

[![Verify portfolio](https://github.com/fabnupi23/software-engineering-portfolio/actions/workflows/verify.yml/badge.svg)](https://github.com/fabnupi23/software-engineering-portfolio/actions/workflows/verify.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

This is an index of twelve independent, production-oriented projects in backend
engineering, artificial intelligence, data engineering and full-stack development.

Each project is its own repository and meets the same Definition of Done:

- Tests run against real services in CI, and coverage is reported from real runs.
- Lint and type checks pass in CI.
- There is a multi-stage Docker build with a smoke test.
- There is architecture documentation, plus an API or pipeline reference.
- There is an `.env.example` and no secrets in the repository.
- It has an MIT license.

A scheduled workflow in this repository checks every week that the projects are still
in that state. It also runs on every push. See [Verification](#verification).

## Projects

### Backend and security

| Project | What it is | Stack |
|---------|------------|-------|
| [AuthForge](https://github.com/fabnupi23/authforge) | Authentication and authorization service: Argon2id, rotating refresh tokens with reuse detection, RBAC, rate limiting | Python, FastAPI, PostgreSQL, Alembic |
| [APIForge](https://github.com/fabnupi23/apiforge) | Document and file management API: versioning, magic-byte upload validation, sharing roles, OpenAPI 3.1 | TypeScript, Express 5, Prisma, PostgreSQL |
| [API Sentinel](https://github.com/fabnupi23/api-sentinel) | Uptime and latency monitoring: `SKIP LOCKED` scheduling, socket-level SSRF guard, signed webhooks via an outbox, live dashboard | Python, FastAPI, PostgreSQL, Redis, React |

### Artificial intelligence

| Project | What it is | Stack |
|---------|------------|-------|
| [RAG Document Assistant](https://github.com/fabnupi23/rag-document-assistant) | Chat with PDFs using local models, with page citations; it refuses when nothing relevant is found | Python, FastAPI, Ollama, LanceDB, Streamlit |
| [Industrial Anomaly Detector](https://github.com/fabnupi23/industrial-anomaly-detector) | IoT sensor anomaly detection on SKAB: baselines vs. Isolation Forest vs. autoencoders, operator metrics, signed model bundles | Python, PyTorch, scikit-learn, FastAPI |
| [VisionAI](https://github.com/fabnupi23/vision-ai) | Satellite land-use classification on EuroSAT: leakage-controlled splits, calibrated confidence, ONNX serving | Python, PyTorch, OpenCV, ONNX Runtime |

### Data engineering

| Project | What it is | Stack |
|---------|------------|-------|
| [DataFlow Engine](https://github.com/fabnupi23/dataflow-engine) | Declarative YAML ETL/ELT pipelines with data-quality gates, quarantine and idempotent loads | Python, pandas, DuckDB, PostgreSQL |
| [InsightBI](https://github.com/fabnupi23/insight-bi) | Business intelligence over one million real retail rows: streaming ELT, star schema, metric layer, dashboards | TypeScript, PostgreSQL, React |

### Full-stack

| Project | What it is | Stack |
|---------|------------|-------|
| [DevFlow](https://github.com/fabnupi23/devflow) | Project and task management with accessible Kanban drag and drop, roles and optimistic locking | TypeScript, React, Express 5, PostgreSQL |
| [CommerceX](https://github.com/fabnupi23/commerce-x) | E-commerce with race-free inventory, idempotent checkout and sandbox payments with signed webhooks | TypeScript, React, Express 5, PostgreSQL |
| [NexusChat](https://github.com/fabnupi23/nexus-chat) | Real-time messaging with ordered, exactly-once delivery, an offline outbox and read receipts | TypeScript, React, Socket.IO, PostgreSQL |
| [EduTrack](https://github.com/fabnupi23/edu-track) | Academic management with an exact grading engine, concurrent gradebook editing and an append-only audit trail | TypeScript, React, Express 5, PostgreSQL |

For each project's features and design decisions, see the
[detailed index](PORTFOLIO_INDEX.md).

## Skills and where to see them

| Skill | Projects that show it |
|-------|-----------------------|
| Authentication, sessions and authorization | AuthForge, APIForge, DevFlow, EduTrack |
| Application security (SSRF, upload validation, CSP, signed payloads) | API Sentinel, APIForge, CommerceX, VisionAI, Industrial Anomaly Detector |
| Concurrency control and transactional design | CommerceX, NexusChat, DevFlow, EduTrack, API Sentinel |
| Distributed-systems patterns (idempotency, outbox, ordering, retries) | CommerceX, NexusChat, API Sentinel |
| Relational modelling and SQL analytics | InsightBI, DevFlow, API Sentinel, EduTrack |
| Data pipelines and data quality | DataFlow Engine, InsightBI |
| Machine learning and deep learning | Industrial Anomaly Detector, VisionAI |
| LLM applications and retrieval | RAG Document Assistant |
| Model evaluation, calibration and serving | VisionAI, Industrial Anomaly Detector, RAG Document Assistant |
| Real-time web (WebSockets, Server-Sent Events) | NexusChat, API Sentinel |
| Accessible data visualization | InsightBI, EduTrack, CommerceX, API Sentinel |
| End-to-end testing (Playwright) | DevFlow, CommerceX, NexusChat, InsightBI, EduTrack, API Sentinel |
| Containers and CI/CD | All projects |

## Shared engineering baseline

```mermaid
flowchart LR
    code[Code] --> quality[Lint, format and type checks]
    quality --> tests[Unit and integration tests<br/>against real services]
    tests --> e2e[End-to-end tests<br/>web projects]
    e2e --> docker[Docker build and<br/>compose smoke test]
    docker --> main[(main branch)]
    main -. weekly .-> verify[This repository:<br/>portfolio verification]
```

All the projects use the same practices for layout, configuration, quality, testing,
security, delivery and documentation. These are described in
[ARCHITECTURE.md](ARCHITECTURE.md), which also links each project's architecture
document. Publication dates and CI status are listed in
[GITHUB_REPOSITORIES.md](GITHUB_REPOSITORIES.md). The order the projects were built in
is in [PROJECT_ROADMAP.md](PROJECT_ROADMAP.md).

## Verification

[`portfolio.json`](portfolio.json) is the single list of projects.
[`scripts/verify_portfolio.py`](scripts/verify_portfolio.py) uses only the Python
standard library and the read-only GitHub REST API. For each repository it checks that:

- the repository exists and is public;
- it is not archived;
- its license is MIT;
- it has a README;
- its latest completed CI run on the default branch succeeded.

It also fails if any index document is missing a link to a project.

```bash
python scripts/verify_portfolio.py --offline   # document checks only
python scripts/verify_portfolio.py             # plus GitHub checks
python -m unittest discover -s tests -v        # the verifier's own tests
```

One run makes three API requests per repository (36 in all). The unauthenticated limit is
60 requests per hour, so for repeated local runs set `GITHUB_TOKEN`, for example with
`GITHUB_TOKEN=$(gh auth token)`. The script never prints the token. If the API refuses a
request, the script stops with exit code 2 and a message instead of a partial report.
The workflow in
[.github/workflows/verify.yml](.github/workflows/verify.yml) runs the tests and the
verifier on every push, every Monday, and on demand. It writes the report to the job
summary.

## Repository layout

```text
.
├── README.md                  # this index
├── PORTFOLIO_INDEX.md         # detailed description of every project
├── ARCHITECTURE.md            # shared engineering baseline and links to each project
├── GITHUB_REPOSITORIES.md     # repositories, versions, CI status and dates
├── PROJECT_ROADMAP.md         # build order and Definition of Done
├── portfolio.json             # list of projects used by the verifier
├── scripts/verify_portfolio.py
├── tests/test_verify_portfolio.py
├── pyproject.toml             # project metadata and Ruff settings
├── CHANGELOG.md
├── LICENSE
└── .github/workflows/verify.yml
```

## Related work

[TFM](https://github.com/fabnupi23/TFM) is a Master's thesis project on IoT anomaly
detection. It is still in progress and is kept outside this index.

[VECTOR SPACE AI LAB](https://github.com/fabnupi23/VECTOR-SPACE-AI-LAB) is a separate,
independent research initiative with its own repositories and publication workflow. It is
not affiliated with NASA or any other organization. Its first project,
[vector-space-data-engineering](https://github.com/fabnupi23/vector-space-data-engineering),
is a tested, reproducible pipeline for the NASA C-MAPSS simulated turbofan dataset, with
data contracts, lineage, engine and storage benchmarks, and a technical-report draft that
is not peer reviewed. The research projects are kept outside this index because they
follow a research workflow (experiments and manuscripts) rather than this Definition of
Done.

## License

[MIT](LICENSE) © 2026 Fabián Núñez
