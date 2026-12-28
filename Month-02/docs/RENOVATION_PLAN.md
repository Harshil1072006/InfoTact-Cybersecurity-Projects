# Month 2 complete repository renovation plan

Base: Infotact-group-01/Month-2_Project-2, main c10cfd6c2a9ae4e7a439df621bc2c4a329bd3c53 (59 original tracked files). Preserve original Git history and all training fixtures/reports. Work is proposed on a separate branch; this review has read-only GitHub access.

## 1. Stabilize the application (implemented in this patch)

- Authentication: separate access and refresh token validation, bound accepted HS256 signatures, ephemeral local key, production key-length check, no rejected passwords reflected in validation errors, duplicate registration race addressed, valid bcrypt dummy hash for unknown accounts, reject inputs exceeding bcrypt's 72-byte limit.
- Product/cart: shared price/stock/tag/name/type validation, normalized integer quantities and numeric prices, quantity caps and zero-removal, deleted product check, shared integer-cent cart/order pricing.
- Orders: allowed lifecycle transitions, cancellation inventory restoration once, owner-scope regressions, simulated payment clearly marked, bounded address fields and field allowlist.
- Launch: loopback host, explicit opt-in trusted proxy, corrected local Compose hierarchy and nginx include mount, local ports, opt-in isolated analytics profile.
- CI: canonical Node build, generated ephemeral DAST key instead of missing secret, optional Sonar condition, job result summary in place of the broken unattended email script. Original prototypes preserved, no messages sent. Existing tests migrated into active Jest scope, regression coverage expanded.
- Dependencies: update locked same-major versions and rerun tests; unresolved advisories must remain visible. Do not lower severity thresholds or mark a blocked gate green.

## 2. Refactor architecture (next milestones, not completed)

| Workstream | Current evidence | Proposed implementation | Acceptance |
|---|---|---|---|
| Authentication lifecycle | In-memory stateless tokens; logout acknowledges, no revocation | Persistent user/session repository, short-lived access, rotated one-use refresh tokens, revocation, managed admin/manager provisioning | Logout invalidates refresh session, role changes take effect, keys rotate and no secrets logged |
| Commerce persistence | Maps in `app/src/models/store.js`; transaction boundaries not persistent | PostgreSQL migrations; unique normalized emails/SKUs; transactional stock reservations/order writes, idempotent checkout, explicit decimal currency fields | Concurrent checkout prevents oversell; rollback leaves no partial order; restart retains data |
| Error/observability | Winston/Morgan; untested prototype Elasticsearch mail scripts | Structured event schema, redacted request IDs and server errors; safe audit event outbox; bounded ingestion and local dashboard with synthetic scan reports | No personal fields/token contents in logs; report validation, failures visible without real email |
| Container/runtime | Non-root image, local Compose and proxy; no Docker runtime present in review | Read-only runtime FS where possible, fixed image digest, health/startup checks, resource limits; CI-generated isolated runtime network | Build with approved engine; health on loopback; no externally exposed dev endpoints |
| Supply chain | Older dependencies, historical scanner reports | Track npm advisories, inspect dev/prod separately, upgrade supported versions, lockfile, SBOM and artifact digest/attestation; pin trusted actions/images | Fresh lock install, local tests, no unresolved critical/high without approved documented exception |
| Pipeline | Existing 5 gates, skipped stages possible, fixture demo treats scanner failure ambiguously | Independent report-producing gates; explicit PASS/FAIL/ERROR/SKIP with timestamps; validate required evidence; gate checks scanner execution and actual report result; separate fixture assertions | A clean local app yields reports; seeded intentional failures yield actual finding evidence; scanner crash produces ERROR not PASS |
| Infrastructure | Terraform private/subnets, EC2, RDS, ALB, WAF and encrypted storage; bootstrap only writes MOTD, no approved runtime deployment | Split network, identity and compute modules; real bootstrap/deployment artifacts, IAM, KMS service policies, SSM endpoints/private egress and DB connectivity; encrypted remote state in pre-created approved account | terraform fmt/validate/Checkov and reviewed plan; approved AWS test only after cost and scope review; ALB health and RDS link proved |
| Documentation & demo | Previously duplicated README, inconsistent path and incomplete architecture | Track current verified run, local setup, architecture, API tests, limitation register and staged demo script | Reviewer reproduces local test results without paid services; no claim of a production system |
| Legacy artifacts | Root Flask and Week1, archived scanner reports and intentionally unsafe fixtures | Label historical/isolated; do not execute vulnerable fixtures; consolidate duplicate test roots only after checking | Original history and evidence retained; no secret leaks; canonical start command unchanged |

## 3. Release acceptance checklist

1. Create a new branch from verified base. Apply the patch, review the diff, run npm ci/lint/tests/test:ci.
2. Run dependency audit, preserve complete output; resolve or explicitly record unresolved advisory gates. Do not fake a passing pipeline.
3. Validate Compose config, run disposable API + Nginx locally, confirm API health, auth and product GETs. Verify binds and cleanup; use no live customer data.
4. Run only approved local defensive SAST/SCA/IaC and image scan steps; ZAP only against the disposable local target. Scanner unavailable = blocked, not safe.
5. Terraform syntax/format and static policy checks only until an authorized sandbox account, cost controls and deployment scope are provided. Do not apply this reference as-is.
6. Capture actual terminal outputs, test and scanner artifacts with versions/dates; review known limitations. Create a PR after team review and authorized write access; no overwrite/force push.
7. Demo: local API health → synthetic registration → product catalog → cart → simulated order → status/cancel → test results → gate evidence → explicit limitations. Keep personal credentials and third-party targets out of demo.

## Known gaps

No persistent identity/DB, real payment processing, authenticated production observability, token revocation, immutable deployment, native Docker run, full CI execution, real Terraform deployment or proof of scanner success. Existing historical `Security_report/` findings are not current results. The vulnerable fixture workflow is not proof of application security. Product inventory and existing order records may diverge if a product is later deleted; use a soft-delete/persistent ledger in the next milestone.
