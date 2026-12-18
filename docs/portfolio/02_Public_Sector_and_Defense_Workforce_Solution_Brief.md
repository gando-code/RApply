# Public Sector and Defense Workforce Solution Brief

Audience: Civilian agencies, defense workforce programs, primes and institutions

**Decision:** Evaluate workforce interoperability and continuity in a non-operational, synthetic-data sandbox. No classified or combat-system scope.

## Mission fit

Use cases: secure civilian IT recruitment, skill-transfer mapping, paid training pathways, personnel administrative continuity and transparent requisitions. Defense contractors and government employers may use independently hosted gateways. The protocol never assigns clearances, rank, deployment, eligibility or mission command; those remain with authorized authorities.

## Denied-network resilience

Local encrypted intake and read-only cached job manifests; version timestamps and expiration distinguish stale from current data. Queued requests use signed scoped envelopes, local outbox and reconciliation on reconnection. Offline grants must be explicit and narrow; revocation knowledge may be stale. Default hold high-risk actions during partition. No guarantee of exactly-once delivery or global revocation.

## Eight work packages

WP1 schemas/conformance: TCP/OJCP mapping and versioned fixtures. WP2 identity/evidence: verified issuer, status, consent. WP3 reciprocal matching: explanation and manual alternate. WP4 agent gateway: REST/MCP/A2A. WP5 covenant kernel: bounded delegation, signed version and atomic local reservation. WP6 continuity: offline queues, replay and unknown delivery. WP7 governance: accessibility, job-related validity, independent fairness and legal review. WP8 pilot: sandbox, measurement and after-action report.

## Acquisition pathways

Explore market research/RFI, approved subcontract with prime, agency research collaboration and commercial procurement only when FAR Part 12 applicability is established [FAR]. SBIR/STTR requires live solicitation and eligibility review [SBIR]; neither a current award nor active eligibility is asserted. For federal cloud, assess FedRAMP applicability and agency authorization of the actual information system [FedRAMP]. No ATO, CMMC assessment or government clearance is claimed.

## 120-day gate

Day 1-30 WP1-2: schema and test corpus accepted. Day 31-60 WP3-5: local implementation and reproducible tests. Day 61-90 WP6-7: partition, consent, accessibility and security verification. Day 91-120 WP8: controlled sandbox demonstration, decision memo and residual-risk register. Live data only after separate authorization.

## Boundaries

Do not ingest classified, CUI, clearance determinations or operational readiness records absent explicit authorized environment and controls. Demonstrate synthetic personnel records and role facts. Human decision authorities retain final employment decisions; accommodations and protected data isolated from ranker.

## References
- [FAR] FAR 12.102 applicability: https://www.acquisition.gov/far/12.102
- [SBIR] SBIR/STTR eligibility FAQ; verify live solicitations: https://www.sbir.gov/faq/eligibility-requirements
- [FedRAMP] FedRAMP consolidated rules for agencies, 2026: https://www.fedramp.gov/2026/agencies/use/
- [NIST] NIST AI 600-1 GenAI profile: https://doi.org/10.6028/NIST.AI.600-1
- [US] EEOC, role in AI and employment discrimination: https://www.eeoc.gov/sites/default/files/2024-04/20240429_What%20is%20the%20EEOCs%20role%20in%20AI.pdf
- [CA] California OAL approval, automated employment decision systems, effective Oct 2025: https://calcivilrights.ca.gov/wp-content/uploads/sites/32/2025/06/Notice-of-Approval-regulations-automated-employment-decision-systems.pdf

Research proposal, unclassified; no endorsement, award, certification or validated commercial superiority.
