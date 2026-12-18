# Draft Security Assessment Plan

No approved assessment or IATT. Sponsor identifies AO, approved test window,
authorized networks, assets and independent assessor. Synthetic test only.
Preconditions: no actual job applications, no real user data, no external payment,
no external attack activity, no public listening service. Record versions and
test hashes; approved rollback, incident contacts and stop conditions required.

| Test | Procedure | Acceptance evidence |
|---|---|---|
| AC-3/6 | Attempt out-of-scope recipient/action, expired grant, parent revoke | deny, no resource allocation |
| AC-4 | Allowlist disclosure fixtures and adversarial nested payload | no unauthorized fields; nested enforcement future |
| AU-2/9 | hash-chain audit fixture, modification test | detected mutation; protected external log future |
| CM-3/SA-11 | lint, tests, scan, approval record | results, independent review, no critical unresolved defects |
| SI-10 | negative amounts, mismatched revision, duplicate transaction | explicit deny or same payload state |
| SC-5 | concurrent resource contention | no overspend; scaling/DoS testing deferred |
| CP-10 | simulate uncertain receipt | no blind retry; external disaster recovery still TBD |
| IA-2/5/SC-13 | actual identity, issuer signatures, key lifecycle | NOT IMPLEMENTED; separate assessment required |
| RA-5/SI-2 | dependency and vulnerability scanning | required CI evidence; patch SLA and remediation owner |
| Privacy/accessibility | manual path, relevant validation, subgroup exposure | independent assessment and participant consent before deployment |

Stop for any unauthorized action, confidential data exposure, fabricated evidence,
critical vulnerability, or deviation from test authorization. Assessor drafts SAR
with methods, observed outcomes, limitations, risk and POA&M; no self-issued ATO.
