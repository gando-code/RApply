# Draft System Security Plan — synthetic prototype only

Owner / AO / ISSO / assessor / privacy official: **TBD by institutional sponsor**.
Boundary revision: prototype v0.1.0. No declared categorization or control baseline.
Environment: local Python process, local SQLite fixture database in temp dir;
optional loopback FastAPI demonstration; public GitHub source and CI are development
services, not an authorized production boundary. External internet, real ATS,
payments, PIIs, credentials, CUI, classified network and operational defense
processes excluded. Architecture: synthetic fixtures -> deterministic policy/match
logic -> local transactional ledger -> test report; optional local GET endpoint.
No real users, roles, remote identity, encryption-at-rest or managed keys yet.

Data: invented names/IDs, fictional skills/jobs; test database disposable; public
evidence reports contain no actual participant records. No production retention
schedule claimed. Access restriction relies on local OS and GitHub operator controls,
which require separate assessment. Prototype signatures/receipts are not real.
Threats: malicious inputs, scope expansion, stale grant, race, duplicate, disclosure,
supply-chain compromise, prompt injection, discrimination, unavailable receiver.

Control implementation evidence: see control_crosswalk.csv; status is PARTIAL or
NOT IMPLEMENTED, not compliant. Control inheritance, cryptographic standards,
network architecture, asset inventory, backup, personnel security, separation
of duties and incident reporting require sponsor-approved designs and verification.
Change control: review every proposed code change, lint, tests, scan, release
provenance, risk review, stop on findings. No claimed branch protection until verified.
