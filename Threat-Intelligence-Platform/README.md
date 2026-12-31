# Threat Intelligence Platform

A defensive learning implementation for collecting, validating, deduplicating and reviewing indicators of compromise (IOCs). This is a public, personal follow-on snapshot of internship team work with separately dated portfolio improvements. It is not a deployed SOC, financial institution system, or proof of production monitoring.

[Architecture](#architecture) · [Try the offline demo](#try-the-offline-demo) · [Source code](#implementation) · [Verification](#verification)

## Architecture

```mermaid
flowchart LR
    A["Public or API feeds"] --> B["Python validation"]
    B --> C["Risk scoring"]
    C --> D["MongoDB"]
    C --> E["Elasticsearch"]
    E --> F["Kibana"]
    G["Local audit logs"] --> H["Logstash"]
    H --> E
    I["Supplemental feeds"] --> J["Read-only review report"]
```

## Try the offline demo

From the repository root, use Python 3.11 or newer.

```bash
cd Threat-Intelligence-Platform
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.cli demo
python -m src.cli review-feeds
python -m pytest tests -q
```

On Windows, create the environment with `py -3 -m venv .venv` and activate it with `.\.venv\Scripts\Activate.ps1`. Both demo commands are offline by default: no external queries, database writes or real firewall changes.

## Implementation

| Component | Purpose |
|---|---|
| [Original feed configuration](feeds.json) | Emerging Threats, Feodo Tracker, URLhaus and a local fixture |
| [API collectors](src/fetch_feeds.py) | AbuseIPDB and AlienVault OTX implementations; credentials required |
| [Supplemental research feeds](src/research_feeds.py) | OpenPhish, Blocklist.de and ThreatFox review-only adapters, added on 31 December 2026 |
| [IOC validation](src/utils.py) | Validates IP addresses, domains, URLs and supported hash formats without visiting indicators |
| [Risk model](src/models.py) | Scores from 0 to 100 using confidence, tags, source, indicator type and age |
| [MongoDB storage](src/db.py) | Composite unique index, first-seen and last-seen tracking and bulk upserts |
| [Elasticsearch indexing](src/es_client.py) | Searchable indicator documents and explicit mappings |
| [Logstash pipeline](logstash/pipeline/logstash.conf) | Reads local ingestion, enforcement and rollback audit logs |
| [Kibana dashboard](kibana/dashboard_export.ndjson) | Saved data view, seven visualizations and dashboard |
| [Policy review prototype](src/enforcer.py) | Simulated enforcement default; no host changes required for the demo |
| [Rollback API reference](src/rollback_api.py) | Simulated review/rollback state and audit endpoints |

## Data and verification

- **200 local tests passed on 31 December 2026**, including the dashboard structural and supplemental feed parser tests.
- The dashboard format and saved-object references were checked. Native Kibana import, Docker runtime, real MongoDB/Elasticsearch connectivity, live external feeds and native Windows enforcement remain unverified for this revision.
- The original ingestion code implements five external provider adapters; the three supplemental review-only adapters add coverage in a separate workflow. The local test feed is not an external provider.
- The project stores indicators and separate application audit logs, not a verified measurement of daily security events or incident response activity.
- Risk score is a heuristic prioritization aid, not proof of compromise or an instruction to block a host.
- Live provider lookup is optional and must comply with provider terms; credentials must remain local. The supplemental review pipeline does not write to an enforcement index. Do not run enforcement against unapproved systems or use real customer data.

[Schema](SCHEMA.md) · [Implementation guide](PROJECT_GUIDE.md) · [Post-internship revision](POST_INTERNSHIP_UPDATE_2026-12-31.md) · [Historical materials](historical-materials) · [Source provenance](../PROVENANCE.md)
