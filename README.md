# RApply — Reciprocal Opportunity & Proof-Carrying Covenants

Research release v0.1.0 (NexusApply v1–v5, SCPC² / CRAVE). Open protocol concept
for job discovery, mutually authorized introductions, career development and
recoverable agreements. **Synthetic-only prototype. No ATO, IATT, cATO,
certification, employment decision, live application, payment or legal agreement.**

## Evidence, not hype

- 69 preserved capability hypotheses (see [registry](docs/research/capability_registry.csv)).
- 28 distinct executable bounded scenarios mapped to all 69 rows as **partial proxies**.
- Real local SQLite transaction contention fixture, scoped/attenuating grants,
  ancestry revocation, digest-bound idempotency, unknown receipt state and local
  audit hash chain. Not authenticated, signed, tamper-proof, or cross-system atomic.
- Deterministic evidence/constraint matching, bounded exact introduction allocation,
  opt-in learning resource filter, missing-outcome bounds, local interface checks.
- Synthetic read-only demonstration API, no live adapters or external action routes.

## Run without paid services

```sh
python -m unittest discover -s tests -v
python -m rapply.experiments > evidence/latest-synthetic.json
python scripts/legacy_diagnostics.py
```

Optional API: `python -m pip install -e '.[api]'` then
`uvicorn rapply.api:app --host 127.0.0.1 --port 8000`.
Only local synthetic GET demonstrations are exposed; do not expose on a public listener.
The design proposes MCP/A2A/OJCP adapters; real authentication, commercial partner
access, network retry guarantees and conformance are unimplemented.

Optional lint: `pip install -e '.[dev]'`; `ruff check . && ruff format --check .`;
`bandit -q -r rapply scripts`. See CI for scheduled safety diagnostics.

## Why these engines

We replace speculative quantum-consciousness/oracle nomenclature with falsifiable
classical architecture: temporal evidence graphs, deterministic constraints and
abstention, bounded allocation, typed assume–guarantee interfaces, transactional
resource guards, explicit uncertain delivery, evidence lineage and causal outcome
bounds. No claim of quantum advantage, universal optimality or proof of employment
improvement. [Mechanism plan](docs/research/ENGINE.md).

## Portfolio and authorizations

- [Institutional index](docs/portfolio/00_Portfolio_Executive_Index.md)
- [120-day statement of work](docs/portfolio/13_Pilot_Statement_of_Work_and_Acceptance_Protocol.md)
- [Feasibility and technical evidence](docs/portfolio/03_First_Principles_Techno_Economic_Whitepaper.md)
- [Sponsorship and capital](docs/portfolio/07_Sponsorship_and_Capital_Stack.md)
- [Authorization boundary and checklist](docs/authorization/README.md)
- [SSP draft](docs/authorization/SSP.md), [SAP](docs/authorization/SAP.md),
  [SAR](docs/authorization/SAR.md), [POA&M](docs/authorization/POAM.csv).
- [Visual concept atlas](docs/portfolio/09_Concept_Atlas.md).
- [Responsible releases](SECURITY.md), [Governance](GOVERNANCE.md).

The paper portfolio (17 PDF documents and 69 concept diagrams) is separately
saved in the project owner's Library. Here are the text source documents and
an independently reproducible visual schematic generator. Portfolio financial
figures and partnership targets are proposals, not commitments.

## License and status

Original reference code Apache-2.0. No third-party platform integration rights,
patent clearance, affiliation, endorsement or production certification implied.
All public examples are synthetic. No sensitive/controlled data in this public repo.
