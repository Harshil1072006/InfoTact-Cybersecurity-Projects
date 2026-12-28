# TIP renovation — architecture, validation and next milestones

## Scope and design

This repository contains both historical learning exercises (WEEK-01 through
WEEK-04, learning session notes, progress documents) and the cohesive application
in `Month-01/PROJECT-01`. Original materials remain available; this update
focuses on the executable project rather than pretending every study script is
a production service.

```mermaid
flowchart LR
    Feed["Configured OSINT feeds or synthetic fixtures"] --> Parser["Normalize and validate"]
    Parser --> Risk["Explainable risk heuristics"]
    Risk --> Mongo["MongoDB: deduplicated observations"]
    Risk --> ES["Elasticsearch: searchable indicator records"]
    ES --> Kibana["Kibana local dashboard"]
    ES --> Review["Policy review / simulation"]
    Review --> Demo["Isolated demo state and logs"]
    Review -. authorized Windows only .-> Host["Existing host integration"]
    Demo --> API["Local rollback API"]
```

## Implemented in this update

| Area | Change |
| --- | --- |
| Discoverability | Root quick start links to the actual source folder |
| Indicator quality | Strict IP/domain/hash/HTTP(S) validation, case normalization for domains/hashes, timezone-aware timestamps, repeated tags no longer inflate score |
| Feed parsing | Malformed lines are skipped rather than mislabelled as IPs |
| Test isolation | Explicit memory database mode, tested public mongomock API |
| Demo experience | Synthetic JSON report through the actual CLI; no service or network required |
| Local service exposure | Compose ports bound to loopback |
| Enforcement safety | Simulated by default, separate demo state and logs, explicit Windows/administrator gate; threshold passed to the query |
| Rollback API | Simulation default, live API-key requirement, no wildcard CORS, loopback launch only, strict JSON and confirmation type, bounded audit query |
| Data separation | Demo loader now uses a labeled, separate index with no destructive reset; manual and CSV imports offer local previews |
| Quality | Root workflow for Windows/Linux Python 3.11/3.12 tests and offline demo; regression coverage below |

## Next milestones

1. **Make persistence explicit:** move storage and configuration behind injected
   repositories; persist database mode and server health in each ingestion result.
   Replace silent partial success with structured inserted/updated/rejected/failed
   counts and stable run identifiers. Add MongoDB/Elasticsearch integration tests
   in a disposable local environment before changing existing data formats.
2. **Improve provenance and analyst review:** track original source, observation/
   ingestion times and confidence reasons per indicator. Add bounded retention,
   provenance-aware deduplication and human approval for any real policy change.
   Scores are heuristics, not calibrated probabilities or evidence of compromise.
3. **Separate state and effects:** introduce a read-only planning interface,
   transactional state storage, concurrency handling and reconciliation of partial
   firewall operations. Use only controlled Windows test hosts for validation.
   Existing netsh integration is not certified and has not been live-tested here.
4. **Harden serving:** authenticated local service, restrictive CORS and scoped
   permissions, schema validation, transport security for non-loopback deployments,
   rate limits, protected logs and credentials. Replace Flask development server
   only after a deployment review. Container services currently remain local dev.
5. **Improve visibility:** add service readiness and stale/error status to the
   Kibana views; distinguish synthetic observations, external intelligence and
   verified incidents. Provide a replayable, timestamped demo and failure cases.
6. **Release evidence:** reproducible dependency lock, dependency/security review,
   fixture/license audit, CI matrix and controlled platform acceptance evidence.
   Review historical tracked logs and bytecode separately rather than dropping
   existing team artifacts without approval.

## Acceptance criteria

- Offline demo returns valid JSON and cannot perform network/firewall operations.
- Invalid indicators are rejected, timestamps are UTC, duplicate tag scoring is stable.
- Mock rollback cannot mutate live state or affect hosts; malformed input is rejected.
- Unit suite passes with no live feed credentials or database connections.
- Existing reports and historical learning artifacts are preserved.
- Native Windows firewall, live feed integrations, Docker/Kibana and production
  deployment require separate verification. Do not claim they passed from mocks.

## Local validation evidence

Reviewed against main commit `0576b4ebc83843ea1d0750cceebefd459309ef19`.

| Evidence | Result |
| --- | --- |
| Original test suite | 161 passed |
| Refurbished test suite | 194 passed (33 additional parameterized/regression cases) |
| Python source syntax | 38 tracked and newly added Python files parsed |
| CLI offline demo | six synthetic inputs, five accepted, one rejected, one review item |
| Manual / CSV preview | validated without socket connections or service writes |
| Dependency consistency | pip check passed |
| Environment | Python 3.12.16, Linux cloud environment |
| Native firewall, live external feeds, MongoDB/ELK, Kibana browser | Not run; require isolated integration validation |

The GitHub Actions workflow is now correctly located at repository root. Its
Windows and Linux CI results are separate from the locally verified test result.
