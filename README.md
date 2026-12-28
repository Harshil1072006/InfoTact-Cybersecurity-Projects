# InfoTact Cybersecurity Projects

Two refurbished cybersecurity internship team projects, kept in separate directories so each can be run and reviewed independently. This repository is a personal follow-on snapshot; it is not the original InfoTact team repository, nor a claim of sole original authorship.

## Projects

| Project | Language | What it does | Local verification |
|---|---|---|---|
| [Month 01: Threat Intelligence Platform](Month-01/Month-01/PROJECT-01/README.md) | Python | Local threat intelligence ingestion, IOC validation, risk scoring, review and simulated policy enforcement | 194 tests passed (161 original + 33 regression cases) |
| [Month 02: DevSecOps e-commerce pipeline](Month-02/README.md) | JavaScript | Express commerce API, authentication and order handling, container/IaC security and CI/CD reference | 57 tests passed; 90.67% line coverage; lint passed |

## Run locally

### Month 01
```bash
cd Month-01/Month-01/PROJECT-01
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.cli demo
python -m pytest tests -q
```
The demo uses synthetic inputs and does not contact live threat feeds or change host firewall rules.

### Month 02
```bash
cd Month-02/app
npm ci
npm run lint
npm run test:ci
npm run audit:ci
```
The local audit findings dropped from 82 to 11; 3 high and 2 critical findings remain. The audit is not green. Treat this as a learning and review project, not a production-ready system. The localhost health/catalog smoke test returned HTTP 200.

## Roadmaps and evidence

- [Month 01 renovation plan](Month-01/Month-01/PROJECT-01/RENOVATION_PLAN.md)
- [Month 02 renovation plan](Month-02/docs/RENOVATION_PLAN.md)
- [Month 02 verification report](Month-02/docs/VERIFICATION.md)
- [Source provenance and limitations](PROVENANCE.md)

The original project-level workflows remain included for reference. Nested workflow directories do not run automatically as GitHub Actions in this combined repository. Docker/ELK, Terraform, native Windows, live feeds and hosted CI were not verified here. No deployment or real firewall action was performed.

Use the projects only in authorized learning and test environments.
