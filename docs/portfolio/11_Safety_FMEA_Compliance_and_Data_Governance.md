# Safety, FMEA, Compliance and Data Governance

Audience: Security, privacy, legal, labor and institutional review

**Decision:** Approve only bounded sandbox use until validated controls, human remedy and jurisdiction-specific assessment are in place.

## FMEA table in prose (severity 1-5; provisional)

S5 unauthorized action: deterministic mandate/atomic guard; negative concurrent tests. S5 cross-tenant disclosure: deny default, isolation, red-team and audit. S5 discrimination: job analysis, data minimization, independent group audits, accessible manual access, appeal. S4 stale job or false evidence: freshness, issuer checks and uncertainty. S4 duplicate delivery: outbox, stable key where supported, unknown hold. S4 prompt manipulation: treat as data, isolate tools. S4 allocation overspend: transactional reservations. S3 unresponsive provider: timeout/reconciliation. S4 biased outcome metric: missingness and independent baseline. Occurrence/detection not measured; no fabricated risk priority numbers.

## Legal boundary

US anti-discrimination and disability protections apply [US]. California ADS regulations effective October 2025 [CA], NYC applicable AEDT bias audit/disclosure requirements [NYC], EU employment-related high-risk obligations subject to classification and consolidated timing (Dec 2 2027 for specified Annex III systems) [EU]. Counsel must assess actual deployment, law changes, notices, records and jurisdictions. Human final decisions alone do not automatically ensure compliance.

## Data governance

Purpose-limited profile collection; minimal disclosure; separate optional demographic audit store; no protected-attribute or disability inference in matching; user access/correction/export/deletion subject to lawful obligations. Retention schedule by data and jurisdiction; do not promise deletion of delivered records. Encrypt, least privilege, segregate tenants, logging with redaction; no personal data on public blockchain. Declare provider, subprocessors, data residency and incident path.

## Security and continuity

Threats: malicious listings, credential forgery, agent impersonation, tool manipulation, authorization replay, compromised issuer, insider misuse, correlation, stale partitions. Use authenticated keys, scoped OAuth, evidence status, hardened input parsing, isolation and deterministic guard. Incident halt and notification procedure with designated owner; rehearse backup/restore. No production certifications claimed.

## Human remedy

Clear reason and evidence references; correction and appeal; accessible non-digital alternative; never automatic rejection from unknown data. No involuntary productive unpaid trials, training debt, universal employability score or priority selling. Independently evaluate benefit and unequal burdens.

## References
- [US] EEOC, role in AI and employment discrimination: https://www.eeoc.gov/sites/default/files/2024-04/20240429_What%20is%20the%20EEOCs%20role%20in%20AI.pdf
- [CA] California OAL approval, automated employment decision systems, effective Oct 2025: https://calcivilrights.ca.gov/wp-content/uploads/sites/32/2025/06/Notice-of-Approval-regulations-automated-employment-decision-systems.pdf
- [NYC] NYC DCWP, automated employment decision tools: https://www.nyc.gov/site/dca/about/automated-employment-decision-tools.page
- [EU] EU AI Act consolidated text July 2026: https://eur-lex.europa.eu/legal-content/en/ALL/?uri=CELEX%3A02024R1689-20260727
- [NIST] NIST AI 600-1 GenAI profile: https://doi.org/10.6028/NIST.AI.600-1
- [OWASP] OWASP agentic applications 2026, agent goal hijack: https://genai.owasp.org/agentic-applications-2026/asi01-agent-goal-hijack/
- [RAR] IETF RFC 9396, OAuth Rich Authorization Requests: https://www.rfc-editor.org/rfc/rfc9396
- [DPoP] IETF RFC 9449, DPoP: https://www.rfc-editor.org/rfc/rfc9449

Research proposal, unclassified; no endorsement, award, certification or validated commercial superiority.
