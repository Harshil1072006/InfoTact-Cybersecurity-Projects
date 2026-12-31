# Implementation guide — Threat Intelligence Platform

This guide explains the current public learning implementation. It describes code and test evidence, not unverified customer deployments or original internship production outcomes.

## How the data flows

1. `src/fetch_feeds.py` reads configured text feeds and two authenticated APIs through Python requests. It skips credential-dependent providers when keys are absent. Provider access and results are not guaranteed.
2. `src/utils.py` validates indicators offline; `src/models.py` defines normalized Pydantic records and assigns a heuristic risk score based on confidence, tag severity, source weighting, indicator type and age.
3. `src/db.py` writes to the MongoDB `tip.indicators` collection using a unique compound index on indicator and source. Bulk upserts preserve the original first-seen timestamp and refresh last-seen information. A local in-memory mode supports tests.
4. `src/es_client.py` provides an Elasticsearch index and bulk indexing. The file `logstash/pipeline/logstash.conf` describes a separate pipeline for application audit logs. The two kinds of records should not be conflated.
5. Kibana saved objects in `kibana/dashboard_export.ndjson` define seven charts and a dashboard; format and reference integrity are verified by tests, not a native Kibana import.
6. `src/research_feeds.py` adds three supplemental read-only adapters. The preview has explicit fixture/live modes, per-source status, rejected and duplicate counts. It never visits indicator URLs and never changes a firewall.

## Safe demonstration

From the repository root:

```bash
cd Threat-Intelligence-Platform
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.cli demo
python -m src.cli review-feeds
python -m pytest tests -q
```

The default demo is synthetic. To inspect the original implementation use the source and configuration under this directory; read provider terms before choosing live lookup. Optional local services are described in `docker-compose.yml`; configure secrets through a local `.env` file copied from the example. Never expose development-only unsecured services.

## Evidence and limitations

The current revision passed 200 local tests. The original and new provider adapters have not been verified through live end-to-end ingestion, native Kibana import remains pending, and the simulated policy and rollback features are not proof of actual firewall operations. The demo datasets, illustrative logs and retained historical learning materials are not proof of independent production work, daily SOC alert counts or a customer deployment.

[Public project overview](README.md) · [Data model](SCHEMA.md) · [31 December update](POST_INTERNSHIP_UPDATE_2026-12-31.md) · [Provenance](../PROVENANCE.md)
