# Authorization readiness, not authorization

**Status: NOT AUTHORIZED.** Public, synthetic-only engineering prototype. No NIST
baseline determination, security assessment, FIPS validation, agency ATO, Interim
Authorization to Test (IATT), continuous ATO (cATO), FedRAMP certification, CMMC,
or authority to process CUI has been obtained. The AO and sponsor determine
applicability, boundary, categorization, tailored baselines, acceptable risk, test
scope and signing decisions; a source repository cannot confer authorization.

## Reference baseline (reviewed 17 Dec 2026)

- [NIST SP 800-18 Rev 2 (final June 30, 2026)](https://csrc.nist.gov/pubs/sp/800/18/r2/final): interconnected security, privacy and C-SCRM plans; see [SSP](SSP.md), [privacy plan](PRIVACY_PLAN.md) and [C-SCRM plan](CSCRM_PLAN.md).
- [NIST SP 800-37 Rev 2 RMF](https://csrc.nist.gov/pubs/sp/800/37/r2/final).
- [SP 800-53 / 53A Release 5.2.0 announcement](https://csrc.nist.gov/News/2025/nist-releases-revision-to-sp-800-53-controls).
- [DoDI 8510.01 (2022)](https://www.esd.whs.mil/Portals/54/Documents/DD/issuances/dodi/851001p.pdf).
- [DoD cATO memo (2022)](https://dodcio.defense.gov/Portals/0/Documents/Library/20220204-cATO-memo-Signed-Cleared.pdf);
  [cATO evaluation criteria](https://dodcio.defense.gov/Portals/0/Documents/Library/cATO-EvaluationCriteria.pdf).
- [NIST OSCAL assessment layer](https://pages.nist.gov/OSCAL/documentation/schema/assessment-results-layer/).
- [NIST SSDF SP 800-218 final](https://csrc.nist.gov/pubs/sp/800/218/final);
  [SSDF Rev 1 IPD (draft, not baseline)](https://csrc.nist.gov/pubs/sp/800/218/r1/ipd).
- [SP 800-171 Rev 3](https://csrc.nist.gov/pubs/sp/800/171/r3/final) only upon applicable contract requirements; CUI out of scope.
- [FedRAMP 2026 continuous monitoring rules](https://www.fedramp.gov/2026/providers/rev5/d/collaborative-continuous-monitoring/)
  only if applicable to actual cloud offering and use.
- [NIST AI RMF GenAI profile](https://doi.org/10.6028/NIST.AI.600-1).

## Decision gates

1. Prepare: designate AO, owner, ISSO, assessor, privacy and employment-law lead;
   obtain sponsor-approved environment and use case, system owner, data inventory.
2. Categorize: FIPS 199 impact analysis and tailored agency baseline by qualified
   personnel; do not automatically assume low impact even for hiring applications.
3. Select/implement: approved SSP, inherited controls, boundary diagram and explicit
   gaps, identity, key management, logging, secure updates, backups, configuration,
   accessibility, data handling, production incident response.
4. Assess: approved SAP, independent assessor, test records, SAR and POA&M.
5. IATT only if AO signs test-specific scope, dates, networks, data limits and stop
   conditions; not a production authorization. Stop when test authority expires.
6. ATO only after risk acceptance and signed AO authorization decision. No real
   candidate data or operational use before approvals.
7. cATO requires authorized operational boundary, ongoing RMF visibility, real-time
   active cyber defense, approved DevSecOps reference design and AO acceptance.
   A GitHub scheduled build alone satisfies none of these completely.
8. Continually monitor deviations, configuration, patching, incidents, periodic
   assessment, dependencies and revocation; pause risky changes.

Use the SSP/SAP/SAR/POA&M drafts as input to an approved agency workflow.
The provided JSON/CSV is an evidence inventory, NOT an OSCAL-conformant SSP;
convert and validate against sponsor-approved OSCAL schemas and baseline after
categorization. No controlled artifacts belong in this public repo.
