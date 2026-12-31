# Enterprise DevSecOps E-Commerce Lab

A cybersecurity internship project demonstrating how a sample Express commerce API can be assessed with layered security gates. The API, tests, container configuration, AWS infrastructure reference and deliberately vulnerable fixtures live in one repository, but they have different validation boundaries.

**Status:** local implementation/demo. This is not a deployed payment system or a certified production platform. Accounts, carts and orders are in memory; payment is simulated. No actual customer data or credentials are required. The AWS templates are reference IaC, not an automatically provisioned environment.

| Component | Purpose |
|---|---|
| Express API | Registration, login, token exchange, product catalog, cart, order lifecycle |
| Jest + ESLint | Local behavior, authorization, validation, error handling and regression gates |
| Docker and Nginx | Local non-root API container and reverse proxy |
| GitHub Actions | Application quality, Semgrep, Checkov, Trivy and loopback-only ZAP stages |
| Terraform | Proposed AWS private app tier, ALB, WAF, RDS, KMS, S3 and VPC logging |
| Vulnerable fixtures | Intentionally isolated scan-negative examples; **never run/deploy them** |

## Start the local API

Use Node 22 LTS (CI image), npm, and a clean repository checkout. Node 24 was used for local verification of this update; AWS and Docker verification are separate.

```bash
cd app
npm ci --ignore-scripts
npm run lint
npm test
npm start
```

Open http://127.0.0.1:3000/health and http://127.0.0.1:3000/api/products. The default host is loopback. An ephemeral local JWT signing key is generated if `JWT_SECRET` is absent. Existing tokens expire on restart (as do in-memory accounts). For production-mode *local* validation set a fresh random secret of at least 32 characters. See `env.example` for actual supported settings.

Alternative local container path, from the repository root:

```bash
docker compose config
docker compose up --build
```

API: http://127.0.0.1:3000/health. Nginx: http://127.0.0.1:8080/health. Stop with `docker compose down`. Both service bindings are local only. Optional `observability` profile exists for historical Elasticsearch/Kibana exploration, with unauthenticated isolated demo services and local Kibana binding; it is not a verified finding-ingestion system. Don't expose or use it with real data.

## API overview

| Endpoint | Access | Description |
|---|---|---|
| GET /health, GET /api/health | Public | Liveness and version |
| POST /api/auth/register, /login | Public, rate-limited | Synthetic account lifecycle |
| POST /api/auth/refresh | Refresh token | Exchange for access token |
| GET /api/auth/me, POST /api/auth/logout | Access token | Profile and client-side logout acknowledgement |
| GET /api/products[/categories or /:id] | Public | Catalog, search, filtering and pagination |
| POST/PUT /api/products | Admin/manager | Product changes |
| DELETE /api/products/:id | Admin | Product removal |
| GET /api/cart; POST /api/cart/items; PATCH/DELETE /api/cart/items/:itemId; DELETE /api/cart | Customer token | Cart and quantity management |
| GET/POST /api/orders; GET /api/orders/:id | Access token | Create and inspect own orders |
| PATCH /api/orders/:id/status | Admin/manager | Valid status transitions only |
| POST /api/orders/:id/cancel | Owner/admin/manager | Cancel eligible order and restore inventory |

Always send access tokens in the Authorization header, never URLs or logs. Refresh tokens are not valid access tokens. No real card details should be supplied. Admin/manager issuance remains a test-fixture concern pending role provisioning; public registration always creates customers.

## Verification and security gates

```bash
cd app
npm run test:ci           # test results and coverage
npm run audit:ci          # fails if high/critical dependency findings are present
```

The main `devsecops-pipeline.yml` workflow defines ESLint, Jest, npm audit, Semgrep SAST, optional Sonar, Terraform formatting/validation, Checkov IaC, Trivy filesystem/image scans and isolated-container ZAP baseline checks. Gates that are failed, skipped or unavailable are **not** passes. Use job artifacts and the final summary to interpret evidence. Local ZAP must target the disposable sample API only.

The manual `security-gate-demo.yml` workflow is a separate negative-fixture exercise. The expected intentionally red outcome does not prove the normal pipeline succeeded; inspect each scanner result to distinguish a real detection from a scanner error. The original Week 1 Flask proof of concept remains in `WEEK-01/DAY-01/` and at the root; the primary application is `app/src/server.js`. The root compatibility workflow is manual and builds the canonical Node container.

No GitHub workflow, security scanning service or cloud infrastructure was deployed or triggered by this local review. See [renovation plan](docs/RENOVATION_PLAN.md), [architecture](architecture.md) and [verification report](docs/VERIFICATION.md) for specific work and remaining gates.
