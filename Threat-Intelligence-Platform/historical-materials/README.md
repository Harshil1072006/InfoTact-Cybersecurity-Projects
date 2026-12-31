# Finance & Banking — Advanced Threat Intelligence Platform (TIP)

A cybersecurity internship prototype: threat feed ingestion, validation, risk scoring, MongoDB, Elasticsearch/Kibana, and a Windows policy enforcement/rollback lab. The default workflow is now a local simulation; it is not a production banking deployment.

You can access the project implementation by clicking here: **[Threat Intelligence Platform](../)**

## Run an offline demo

```bash
cd ..
python -m venv .venv
# Activate: source .venv/bin/activate (Linux/macOS) or .venv\Scripts\Activate.ps1 (Windows)
python -m pip install -r requirements.txt
python -m src.cli demo
python -m pytest tests -q
```

The demo uses synthetic indicators, never contacts the Internet, and never changes firewall rules. See [project documentation](../README.md), [architecture and renovation roadmap](../RENOVATION_PLAN.md), and [GitHub Actions](https://github.com/Infotact-group-01/Month-01/actions/workflows/tip-tests.yml).

## Week-1 Learning Summaries

- **Day 1 – Introduction to Cybersecurity** – Overview of core cybersecurity concepts and the CIA triad. [Day 1 Summary](WEEK-01/DAY-01/Day1_Intro_Cybersecurity_Summary.md)
- **Day 2 – Fundamentals of Networking and Security** – Basics of networking layers, IP addressing, and security controls. [Day 2 Summary](WEEK-01/DAY-02/Day2_Fundamentals_Networking_and_Security_Summary.md)
- **Day 3 – Cybersecurity Fundamentals** – Key security frameworks, identity & access management, vulnerability management and incident-response roadmap. [Day 3 Summary](WEEK-01/DAY-03/Day3_Cybersecurity_Fundamentals_Summary.md)
- **Day 4 – Lab Setup & Networking Fundamentals** – Practical VM provisioning, OS/tool maintenance, and networking review. [Day 4 Summary](WEEK-01/DAY-04/Day4_Lab_Setup_Networking_Summary.md)

## Week-2 Learning Summaries & Code

- **Day 1 – Threat Intelligence Platform** – Fetching threat intelligence from feeds. [Summary](original-materials/LEARNING_SESSION/WEEK-2/DAY-01.md) | [Code](WEEK-02/DAY-01/threat_fetcher.py)
- **Day 2 – Threat Intelligence Parsing & Risk Scoring** – Filter active threats and scoring. [Summary](original-materials/LEARNING_SESSION/WEEK-2/DAY-2.md) | [Code](WEEK-02/DAY-02/threat_parser.py)
- **Day 3 – Threat Intelligence Risk Analysis & Response** – Severity classification and event logging. [Summary](original-materials/LEARNING_SESSION/WEEK-2/DAY-03.md) | [Code](WEEK-02/DAY-03/threat_logger.py)
- **Day 4 – Threat Intelligence Enrichment & Logging** – GeoIP enrichment and incident logs. [Summary](original-materials/LEARNING_SESSION/WEEK-2/DAY-4.md) | [Code](WEEK-02/DAY-04/threat_enricher.py)
- **Day 5 – Threat Severity Scoring & Critical Alert Filtering** – Prioritization. [Summary](original-materials/LEARNING_SESSION/WEEK-2/DAY-5.md) | [Code](WEEK-02/DAY-05/threat_filter.py)
- **Day 6 – Interactive Threat Search Console** – Search by malware family/country. [Summary](original-materials/LEARNING_SESSION/WEEK-2/DAY-6.md) | [Code](WEEK-02/DAY-06/threat_console.py)
- **Day 7 – Dynamic Threat Scoring Engine** – Live dynamic scoring calculation.[Summary](original-materials/LEARNING_SESSION/WEEK-2/DAY-7.md) | [Code](WEEK-02/DAY-07/threat_scoring.py)

---

> *Last updated: 2026-06-05*
