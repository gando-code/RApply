# Cybersecurity supply chain risk management plan — sponsor review draft
Status: synthetic-only, not approved. Companion to SSP and privacy plan under
[NIST SP 800-18 Rev. 2 (June 2026)](https://csrc.nist.gov/pubs/sp/800/18/r2/final).

| Element | Draft position / evidence required |
|---|---|
| Mission and scope | Public research source, Python runtime, GitHub repository and actions; no controlled workload or production supplier selected |
| Roles | System owner, acquisition, security, supplier risk owner, independent assessor and incident coordinator TBD |
| Criticality | Grant enforcement and matching evidence integrity; CI and external dependencies are trust dependencies; vendor inventory and impact categorization pending |
| Supplier selection | Evaluate provenance, license, vulnerability handling, support life, jurisdiction, subcontractors and contract flow-downs before acquisition |
| Current treatment | Minimal runtime dependency set, commit-pinned action references, static analysis, test gates, CI dependency audit; do not infer supplier assurance from pins alone |
| Planned evidence | Lockfiles with hashes, CycloneDX/SPDX SBOM, signed build provenance, attestations, dependency VEX/triage, protected release approvals, supplier assessments and recovery evidence |
| Incident and change | Quarantine compromised dependency or action, halt deployment, rotate affected credentials, investigate and retest before approved recovery; named operational owners and SLAs TBD |
| Monitoring | Review new dependencies and advisories per release; regularly reassess critical providers; track exceptions and mitigations in POA&M |
| Approval gate | Sponsor validates on actual boundary, determines contractual requirements, accepts residual risk and reviews evidence |

Do not represent automated checks as compliance with supplier-specific federal
contract terms. No certificate or attestation of compliance is issued here.
