# Portfolio revision — 31 December 2026

This is new, post-internship work on the public team-project demo. It is not evidence of earlier internship activity.

## Scope

- Restored the malformed Kibana export to nine standalone saved objects (seven visualizations, a data view, and the dashboard). Valid JSON and reference integrity are covered by tests; native Kibana import is not yet verified.
- Existing ingestion: Emerging Threats, Feodo Tracker, URLhaus, AbuseIPDB, AlienVault OTX; local TestFeed is not external.
- Added three supplemental review-only adapters: [OpenPhish](https://www.openphish.com/phishing_feeds.html), [Blocklist.de](https://www.blocklist.de/en/export.html), [ThreatFox](https://threatfox.abuse.ch/api/). Eight external provider integrations in total, five in the original pipeline and three isolated preview adapters. Provider terms and credentials apply. No live integration test was run.
- Metrics distinguish retrieved and unique feed indicators, duplicates, per-source status, and invalid records; none represents daily SOC alerts, incidents or host security events.
- The review command does not write MongoDB, Elasticsearch, or firewall rules and does not visit indicator URLs.

## Run offline

```bash
python -m src.cli review-feeds
python -m pytest tests -q
```

Optional `python -m src.cli review-feeds --live` queries only provider endpoints. Set `THREATFOX_AUTH_KEY` separately if authorized; missing key is reported explicitly. Do not use these feeds for automatic blocking without independent review.

Historic logs report counts per run, not daily SOC event volume. No claim of eight original live feeds or 500 daily SOC events is supported by this snapshot. The 54-record labeled demo and offline fixtures are test data, not production evidence.
