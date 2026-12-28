# Local validation report — Month 2 renovation

Repository: Infotact-group-01/Month-2_Project-2, original clean main at c10cfd6c2a9ae4e7a439df621bc2c4a329bd3c53. Reviewed 59 tracked files, including source, route/middleware tests, configuration, Docker, workflow definitions, Terraform and historical prototypes/fixtures. This is a proposed patch, not a GitHub commit.

## Actual local tests

Node v24.24.0, npm 11.21.3. npm dependencies installed from the checked-in lock with lifecycle scripts disabled; no external targets, cloud or public deployments.

| Check | Before | Updated |
|---|---:|---:|
| npm ci --ignore-scripts | PASS | PASS |
| ESLint | PASS | PASS |
| Active Jest suites / tests | 4/33 | 7/57 |
| Statements coverage | 82.11% | 90.83% |
| Branches coverage | 60.33% | 80.21% |
| Functions coverage | 88.33% | 95.65% |
| Line coverage | 81.93% | 90.67% |
| npm audit total findings | 82 | 11 |
| High findings | 23 | 3 |
| Critical findings | 7 | 2 |

Updated tests include 16 original previously orphaned middleware tests moved into the actual Jest workspace and 8 additional local synthetic regression scenarios. The 33 previously active tests also pass. Jest's existing force-exit option remains; proper open-handle teardown is a future improvement.

The actual `node src/server.js` entrypoint was started on a temporary loopback-only port. GET /health returned HTTP 200 with status healthy. GET /api/products returned HTTP 200 with six seeded catalog products. The server terminated cleanly (exit 0). No account/credential from the real world was used.

YAML parsing and Compose structural checks succeeded for docker-compose.yml, docker-compose.security.yml, ci-pipeline.yml, devsecops-pipeline.yml and security-gate-demo.yml. This is syntax/structure only, not Docker runtime or Actions validation.

## Dependency gate is NOT green

Fresh audit after updating compatible pinned versions: 0 low, 6 moderate, 3 high, 2 critical = 11. Exit code 1. Remaining high/critical package names: brace-expansion, browserslist, cross-spawn, js-yaml, proxy-addr. Audit results can change when registry advisory data changes. Do not waive these findings or claim the application has no vulnerabilities; remediation may require major-version/API migration and a fresh complete validation.

## Blocked / unverified

Docker and Terraform executables were unavailable. Docker build/Compose runtime, Nginx runtime, Semgrep, Checkov, Trivy, ZAP, actual GitHub Actions workflow and AWS infrastructure deployment were not run. Historical reports and deliberately vulnerable fixtures were preserved and not treated as current evidence. No external services, real dev/prod secrets, mail, public testing or payment processing. No changes to GitHub main or any remote branch; repository permission was pull-only.

## Applying

Use a new branch from the exact original SHA. First run `git apply --check` on the provided patch. Review `git diff` after applying. Only commit/push after reviewing and obtaining permitted repository access. Never force-push main.
