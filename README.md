# InfoTact Cybersecurity Portfolio

**Threat Intelligence · Security Operations · DevSecOps**

A practical security engineering portfolio showing two complementary workflows: collecting and reviewing threat intelligence, and finding security issues during software delivery. Both are available here as independently runnable learning environments. The original team work and later portfolio improvements are documented separately.

[Explore the platform](#architecture) · [Threat intelligence](#threat-intelligence) · [DevSecOps](#devsecops) · [Try the demos](#try-the-demos) · [Verification](#verification)

---

## Explore the project

| Module | What you can explore | Project files |
|---|---|---|
| **Threat Intelligence & SOC** | IOC ingestion, validation, risk scoring, MongoDB storage, Elasticsearch indexing and Kibana visualizations | [Overview](Threat-Intelligence-Platform/README.md) · [Python source](Threat-Intelligence-Platform/src) · [Tests](Threat-Intelligence-Platform/tests) |
| **DevSecOps & Application Security** | Secure Express API, authorization, input validation, dependency hygiene, container and infrastructure scanning | [Overview](DevSecOps-Security-Pipeline/README.md) · [Application source](DevSecOps-Security-Pipeline/app/src) · [Verification](DevSecOps-Security-Pipeline/docs/VERIFICATION.md) |

## Architecture

```mermaid
flowchart LR
    A["Threat intelligence feeds"] --> B["Python: collect and validate"]
    B --> C["Risk review"]
    C --> D["MongoDB"]
    C --> E["Elasticsearch"]
    F["Application audit logs"] --> G["Logstash"]
    G --> E
    E --> H["Kibana dashboard"]

    I["Sample commerce API"] --> J["Code and dependency tests"]
    J --> K["Container and IaC security gates"]
    K --> L["Review findings"]
```

The two tracks demonstrate complementary security operations practices. They are independently runnable; an automated integration between the API and the TIP is not implemented.

## Threat intelligence

### From indicator to analyst review

1. Collect information from external threat-intelligence providers.
2. Validate and normalize IP addresses, domains, URLs and file hashes.
3. Assign risk scores using confidence, source context, tags and age.
4. Store deduplicated records in MongoDB.
5. Index the records in Elasticsearch for searching and visualization.
6. Review trends and audit logs in Kibana.

| Explore the implementation | Open |
|---|---|
| Original feed configuration | [feeds.json](Threat-Intelligence-Platform/feeds.json) |
| Python collectors | [fetch_feeds.py](Threat-Intelligence-Platform/src/fetch_feeds.py) |
| Input validation and risk model | [models.py](Threat-Intelligence-Platform/src/models.py) |
| Database and deduplication | [db.py](Threat-Intelligence-Platform/src/db.py) |
| Search indexing | [es_client.py](Threat-Intelligence-Platform/src/es_client.py) |
| Log parsing | [Logstash pipeline](Threat-Intelligence-Platform/logstash/pipeline/logstash.conf) |
| Dashboard definition | [Kibana saved objects](Threat-Intelligence-Platform/kibana/dashboard_export.ndjson) |
| Supplemental research feeds | [research_feeds.py](Threat-Intelligence-Platform/src/research_feeds.py) |

<details>
<summary><strong>View external provider coverage</strong></summary>

| Original ingestion pipeline | Supplemental review-only adapters |
|---|---|
| Emerging Threats | OpenPhish |
| Feodo Tracker | Blocklist.de |
| URLhaus | ThreatFox |
| AbuseIPDB | |
| AlienVault OTX | |

Eight provider integrations are implemented across two workflows after the 31 December 2026 portfolio update. Live integration tests remain pending. The three supplemental adapters do not write to the database or firewall; the local test feed is not an external provider. Indicator counts are not SOC alert or incident counts.

</details>

## DevSecOps

The sample e-commerce API demonstrates security throughout the software development lifecycle, from writing and testing code to reviewing deployment configurations.

| Security area | How it is represented |
|---|---|
| Authentication & authorization | JWT access and refresh tokens, role-based access, resource ownership |
| Application security | Input validation, rate limits, test coverage and secure error handling |
| Static and dependency analysis | Semgrep, dependency audit, lint and regression checks |
| Container and infrastructure review | Docker, Nginx, Terraform, Trivy and Checkov reference gates |
| Dynamic analysis | Isolated local test application and ZAP pipeline reference |

[Explore API code](DevSecOps-Security-Pipeline/app/src) · [Architecture](DevSecOps-Security-Pipeline/architecture.md) · [Security testing evidence](DevSecOps-Security-Pipeline/docs/VERIFICATION.md)

## Try the demos

<details open>
<summary><strong>Threat intelligence: offline preview</strong></summary>

Requires Python 3.11+.

```bash
cd Threat-Intelligence-Platform
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.cli demo
python -m src.cli review-feeds
python -m pytest tests -q
```

The two demo commands use synthetic fixtures by default, with no external requests or real firewall changes.

</details>

<details>
<summary><strong>DevSecOps: application and security checks</strong></summary>

Requires Node.js and npm.

```bash
cd DevSecOps-Security-Pipeline/app
npm ci --ignore-scripts
npm run lint
npm run test:ci
npm run audit:ci
npm start
```

Open the local API at `http://127.0.0.1:3000/health`. The sample application is not a payment-processing service.

</details>

## Verification

| Check | Recorded result |
|---|---|
| Python unit and regression tests | **200 passed** (31 Dec 2026) |
| JavaScript regression tests | **57 passed** (28 Dec 2026) |
| JavaScript line coverage | **90.67%** |
| JavaScript lint | Passed |
| Kibana saved-object format and references | Verified structurally |
| Dependency audit | **11 findings remain**, including 3 high and 2 critical |
| Native Kibana import, live feeds, Docker, Terraform, hosted CI | Not verified end-to-end |

[Latest threat intelligence update](Threat-Intelligence-Platform/POST_INTERNSHIP_UPDATE_2026-12-31.md) · [DevSecOps test report](DevSecOps-Security-Pipeline/docs/VERIFICATION.md) · [Source provenance](PROVENANCE.md)

---

## About this portfolio

This repository preserves two InfoTact internship team-project snapshots, with separately dated follow-on improvements. The projects are kept internally separate because their runtimes and dependencies differ. This is a personal educational portfolio, not the confidential original deployment or a claim of sole authorship. No real customer data, hosted production SOC, cloud deployment, or live firewall action is represented as verified.
