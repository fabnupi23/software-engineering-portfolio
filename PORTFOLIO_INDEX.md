# Portfolio index

## Backend and software engineering

### AuthForge: authentication and authorization service
[Repository](https://github.com/fabnupi23/authforge)

AuthForge is a FastAPI and PostgreSQL service. It includes:

- Argon2id password hashing.
- JWT access tokens and rotating refresh tokens with reuse detection.
- RBAC with permissions resolved from the database.
- Login rate limiting.
- Alembic migrations and a Docker setup.
- CI that runs tests on PostgreSQL 16 and 17 plus a Docker smoke test.

**Skills shown:** security engineering, async Python, clean architecture, relational
modelling, testing against real infrastructure.

### APIForge: document and file management API
[Repository](https://github.com/fabnupi23/apiforge)

APIForge is built with Node.js, TypeScript, Express 5, Prisma 7 and PostgreSQL. It
includes:

- Versioned documents with streamed downloads.
- Uploads validated by magic bytes, with an extension/content check.
- Owner, editor and viewer sharing.
- Cursor pagination and filters.
- An OpenAPI 3.1 document.
- CI that runs tests on Node 22 and 24 plus a Docker compose smoke test.

**Skills shown:** secure file handling, REST API design, strict TypeScript, Prisma
migrations, authorization design.

### API Sentinel: API uptime and response-time monitoring
[Repository](https://github.com/fabnupi23/api-sentinel)

API Sentinel is a self-hosted uptime monitor: a FastAPI API, a horizontally scalable
asyncio worker, PostgreSQL, Redis and a React dashboard. It includes:

- Scheduling across any number of workers with `FOR UPDATE SKIP LOCKED`, with no broker
  and no duplicate checks.
- SSRF protection at the socket layer: DNS is resolved and vetted by the guard, which
  covers redirects and DNS rebinding.
- An incident state machine with failure thresholds, and a transactional outbox for
  HMAC-signed webhooks with exponential-backoff retries.
- Uptime, average and p95 latency per time bucket computed in SQL (`date_bin`,
  `percentile_cont`), and keyset-paginated history.
- Live dashboard updates over Server-Sent Events relayed from Redis pub/sub, with
  accessible SVG charts and table views.
- CI with a real Redis, Playwright end-to-end tests that verify webhook signatures, and a
  Docker smoke test of both SSRF layers.

**Skills shown:** distributed job scheduling, network security (SSRF), async Python,
reliable messaging (outbox, retries), SQL analytics, real-time web, observability, data
visualization.

## Artificial intelligence

### RAG Document Assistant: chat with your PDFs, with citations
[Repository](https://github.com/fabnupi23/rag-document-assistant)

RAG Document Assistant is a local retrieval-augmented generation system. It includes:

- PDF extraction and page-scoped chunking.
- `nomic-embed-text` embeddings and a LanceDB vector index.
- Grounded answers from `llama3.2:3b` through Ollama, with inline `[n]` citations to the
  file and page.
- A calibrated relevance threshold: when nothing relevant is found, the service refuses
  without calling the LLM.
- Conversation memory in PostgreSQL.
- A FastAPI back end and a Streamlit UI.
- CI with a deterministic offline provider and a Docker smoke test, plus an opt-in
  end-to-end test with real models.

**Skills shown:** LLM application engineering, retrieval design and evaluation, prompt
injection mitigation, async Python, testable provider abstractions.

### Industrial Anomaly Detector: anomaly detection for industrial IoT sensors
[Repository](https://github.com/fabnupi23/industrial-anomaly-detector)

Industrial Anomaly Detector compares a z-score baseline, Isolation Forest and two PyTorch
autoencoders (Conv1D and LSTM) on SKAB, a real water-circulation testbed. It includes:

- Three evaluation protocols. They show that day-to-day drift, not model choice, breaks a
  detector trained on one day (FAR 0.84–0.89). A per-stream baseline gives one deployable
  model with ROC-AUC 0.82 and 2–7 % false alarms.
- Causal windows, thresholds calibrated on normal data only, and an oracle F1 reported only
  as a ceiling.
- Operator metrics (false alarm rate, detection delay, false alarms per hour) next to F1 and
  AUC, generated into a report from 20 reproducible experiment configs.
- Model bundles with SHA-256 checksums and HMAC signatures, verified before any
  deserialisation.
- A FastAPI scoring service with API keys and input limits, and a Streamlit dashboard.
- A compose stack (trainer → API → dashboard) with non-root containers, smoke-tested in CI.

**Skills shown:** machine learning and deep learning (PyTorch), time-series anomaly
detection, experimental design and honest evaluation, ML model packaging and integrity, ML
serving, data visualization.

## Data engineering

### DataFlow Engine: declarative ETL/ELT pipelines with data quality
[Repository](https://github.com/fabnupi23/dataflow-engine)

DataFlow Engine runs pipelines defined in YAML and validated with Pydantic. It includes:

- Sources: CSV, JSON, Parquet and PostgreSQL.
- 12 pandas cleaning and transformation steps (ETL), and DuckDB SQL models (ELT) in a
  sandbox without file or network access.
- 7 types of quality checks, with row quarantine and a gate that blocks bad loads.
- Transactional, idempotent PostgreSQL loads (upsert via staging table and
  `ON CONFLICT`).
- Run tracking in PostgreSQL and HTML data quality reports.
- CI that runs the demo pipelines in Docker and reconciles the mart against its source.

**Skills shown:** data pipeline design, data quality engineering, pandas and SQL
(DuckDB/PostgreSQL), idempotent loading, observability, testing data code.

## Full-stack

### DevFlow: project and task management with Kanban boards
[Repository](https://github.com/fabnupi23/devflow)

DevFlow is a React 19 + Express 5 + PostgreSQL application in an npm-workspaces
monorepo. It includes:

- Kanban boards with drag and drop (pointer, touch and keyboard), fractional ordering
  and optimistic updates.
- Owner / admin / member / viewer roles; non-members cannot probe project ids.
- Optimistic locking on tasks: stale edits get `409` and the editor keeps the user's input.
- Sessions with an in-memory access token and a rotating httpOnly refresh cookie, with
  token-reuse detection.
- Project reports (throughput, cycle time, workload) computed in SQL, and a personal
  dashboard.
- Tests at three levels: API integration tests against PostgreSQL, React page tests, and
  Playwright end-to-end tests under the production Content-Security-Policy.

**Skills shown:** full-stack TypeScript, React state management (TanStack Query),
accessible drag and drop, secure browser sessions, concurrency control, SQL analytics,
end-to-end testing, multi-container Docker delivery.

### CommerceX: e-commerce platform with race-free inventory and sandbox payments
[Repository](https://github.com/fabnupi23/commerce-x)

CommerceX is a React 19 + Express 5 + PostgreSQL store in an npm-workspaces monorepo. It
includes:

- Catalog, guest cart merged at sign-in, and checkout priced on the server in integer
  cents with a price-change guard.
- Stock reserved with conditional SQL updates inside the order transaction: tested with
  eight concurrent buyers for three units, it never oversells.
- Idempotent checkout (`Idempotency-Key`), so retries and double clicks create one order.
- A pluggable payment provider and a built-in sandbox with a hosted payment page, test
  cards, HMAC-signed webhooks processed exactly once, reconciliation when a webhook is
  lost, and automatic refunds for late payments.
- Admin dashboard (revenue chart with a table view, top products, low stock), product
  and stock management with an inventory ledger, and order fulfilment.
- API integration tests against PostgreSQL, React page tests, Playwright end-to-end tests
  under a strict Content-Security-Policy, and a Docker smoke test that buys and pays an
  order.

**Skills shown:** transactional design under concurrency, payment integration patterns
(webhooks, idempotency, reconciliation), full-stack TypeScript, data visualization,
security (signatures, CSP, session handling), end-to-end testing, Docker delivery.

### NexusChat: real-time messaging with ordered, exactly-once delivery
[Repository](https://github.com/fabnupi23/nexus-chat)

NexusChat is a React 19 + Express 5 + Socket.IO + PostgreSQL chat in an npm-workspaces
monorepo. It includes:

- Private 1:1 conversations with live delivery to every open tab, history paging, message
  timestamps, unread counters, read receipts ("Seen"), typing indicators and
  contact-only presence with "last seen".
- Per-conversation, gap-free sequence numbers allocated under a row lock: tested with 50
  concurrent messages from both sides.
- Idempotent sending with a client-generated `clientId`, so retries after lost
  acknowledgements or reconnects store and broadcast a message exactly once.
- A resilient client: offline outbox, catch-up after reconnects and on sequence gaps, and
  access-token renewal over the open socket.
- A socket authenticated like the API: handshake token, session expiry, per-event
  membership checks, frame limits and a per-connection event budget.
- API integration tests with real sockets and PostgreSQL, React tests with a fake socket,
  two-browser Playwright tests (including a cut WebSocket), and a Docker smoke test through
  the nginx WebSocket proxy.

**Skills shown:** real-time systems (WebSockets, Socket.IO), distributed-systems thinking
(ordering, idempotency, at-least-once delivery with deduplication), concurrency control in
SQL, resilient client state, full-stack TypeScript, security of long-lived connections,
end-to-end testing, Docker delivery.

### InsightBI: business intelligence over a real retail dataset
[Repository](https://github.com/fabnupi23/insight-bi)

InsightBI is a React 19 + Express 5 + PostgreSQL business intelligence application over the
real UCI Online Retail II dataset (1,067,371 invoice lines, CC BY 4.0). It includes:

- A streaming ELT pipeline: SHA-256-verified download, XLSX streamed into `COPY`, seven
  ordered data-quality rules with a conservation check (every source row gets exactly one
  outcome), and a star schema built in a shadow schema and published by an atomic swap.
  The full dataset loads in about 80 s.
- A metric layer of ten metrics with explicit additivity per grain, so totals and "Other"
  buckets are never silently wrong (orders summed across products double-count).
- Read-only aggregation APIs (KPIs with comparison coverage, time series with partial
  buckets, breakdowns, cohorts, RFM segments, data quality), with ETag revalidation and a
  cache keyed by data version. Typical answers take 0.1–0.5 s on a million rows.
- Interactive dashboards: filters and cross-filtering kept in the URL, cohort heatmap, RFM
  grid, printable report, keyboard-readable charts with table views, light and dark themes,
  and a strict CSP.
- API tests against PostgreSQL with a hand-computed fixture, React tests, Playwright under the
  production CSP, and a Docker smoke test through nginx.

**Skills shown:** data engineering (ELT, data quality, dimensional modelling), SQL performance
on a million rows, metric design, API caching, data visualization and accessibility,
full-stack TypeScript, end-to-end testing, Docker delivery.

### VisionAI: satellite land-use classification with calibrated confidence
[Repository](https://github.com/fabnupi23/vision-ai)

VisionAI classifies Sentinel-2 image patches from the EuroSAT dataset (27,000 images,
10 land-use classes, MIT licence) and says when it is unsure. It includes:

- A leakage-controlled dataset pipeline: SHA-256-pinned download, perceptual-hash
  near-duplicate detection with a texture gate for flat images, and a stratified group
  split (70/15/15) so near-duplicates never cross splits.
- Three models trained on CPU and compared on the same 4,050 test images: an OpenCV
  feature baseline with logistic regression (accuracy 0.812), a small CNN (0.975) and a
  fine-tuned MobileNetV3-Small (0.975). An exact McNemar test shows the two networks are
  statistically tied.
- Temperature-scaling calibration (ECE about 0.004) and a confidence threshold chosen on
  validation for 99 % precision: the CNN answers 96 % of test images with 99 % accuracy
  and flags the rest for review. Occlusion maps explain each prediction.
- Serving without PyTorch: ONNX Runtime behind a hardened FastAPI service (API keys,
  upload validation by magic bytes, body and pixel limits, rate limiting, signed model
  bundles verified at load) and a Streamlit UI that talks only to the API.
- 115 tests at 98 % coverage, and a CI Docker smoke test of the read-only, non-root
  serving image (1.24 GB, versus 2.27 GB for the training image).

**Skills shown:** computer vision, deep learning (PyTorch, transfer learning), dataset
hygiene and leakage control, model evaluation and calibration, ONNX export and
model serving, API security, MLOps packaging with Docker.

### EduTrack: academic management with exact, audited grading
[Repository](https://github.com/fabnupi23/edu-track)

EduTrack is a React 19 + Express 5 + PostgreSQL platform for schools and universities in an
npm-workspaces monorepo. It includes:

- Terms (draft, open, closed), subjects, course sections with capacity-safe enrollment, and
  invitation-only accounts: administrators issue one-time activation links instead of
  setting passwords.
- An exact grading engine as its own package: integer fixed-point units and BigInt ratios
  rounded once, current and projected grades, excused work, a configurable scale. It is
  verified with property-based tests (fast-check).
- A spreadsheet-style gradebook with atomic batch saves and per-cell optimistic concurrency:
  a colleague's concurrent edit is never overwritten silently. Changes to released grades
  need a reason, and every change lands in an append-only audit table guarded by a
  database trigger.
- Visibility control: students see only released grades, so an unreleased score cannot leak
  even through an average. Closing a term checks readiness and freezes final grades.
- Role-based dashboards, course reports with an accessible grade-distribution chart and
  an at-risk list, a printable report card, a formula-injection-safe CSV export, and light
  and dark themes under a strict CSP.
- 272 unit and integration tests (grading, API against PostgreSQL with a 99-case
  authorization matrix, React), Playwright journeys under the production CSP, and a Docker
  compose smoke test in CI.

**Skills shown:** domain modelling, exact numeric computation, concurrency control in SQL,
database-enforced invariants, authorization design, secure session handling, full-stack
TypeScript, accessible data visualization, end-to-end testing, Docker delivery.
