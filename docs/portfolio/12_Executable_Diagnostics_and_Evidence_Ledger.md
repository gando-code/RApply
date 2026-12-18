# Executable Diagnostics and Evidence Ledger

Audience: Independent researchers, technical evaluators

**Decision:** Reproduce the bounded model checks; treat them as logic evidence only.

## Evidence tiers

E0 concept/documentation; E1 reproducible synthetic fixture; E2 implemented lab component; E3 independent baseline/representative data; E4 controlled pilot; E5 longitudinal independent replication. Program currently E0, selected logic E1. The source directory contains a standard-library diagnostic reproducing the v5 concurrent-event model and delegation tests; prior diagnostics below are reported from conversation outputs, not independently rerun here.

## Prior diagnostics

v2 scalar-only 2/8 appropriate fixture dispositions vs constrained 8/8; capacity example 4 excess introductions vs 0 with preference score 561 vs 527. v3 three-candidate greedy 2 introductions score 187 vs exhaustive 3 score 278; 9/9 synthetic delivery states. v4 bounded in-memory exploration 149 states, 1,572 transitions, depth 8, zero specified violations, 10/10 fixtures. These are designed examples, not measurements of product or comparative market advantage.

## Rerun v5 results

Two $70 requests against $100 with revocation timing. Enumerated 30 orderings: cached check 18 unsafe (12 overspend, 14 post-revocation, overlapping); atomic model 0 unsafe. Delegation fixture: narrow child allowed, 4 expansion requests blocked. Source diagnostics.py and diagnostic_results.json included. No database concurrency, signatures, receiver enforcement, field data or real payments tested.

## Next experiments

T1 independently generated schema/conformance corpus; T2 genuine database transactions with racing processes/revocations; T3 signature mutation, replay and issuer revocation; T4 downstream sandbox uncertain receipt and crash/restart; T5 alternate baseline and held-out synthetic then consented data; T6 accessibility and independent audit; T7 cost/energy instrumented; T8 opt-in controlled pilot. Critical regression blocks live deployment.

## Evidence metadata

Record UTC run time, commit digest, environment versions, test identifiers, assumptions, dataset source/consent, outputs, known limitations, reviewer, failures, and signed receipt where appropriate. Preserve reproducible failures and version history. Targets are not results.

## References
- [SCITT] IETF RFC 9943, SCITT architecture: https://www.rfc-editor.org/info/rfc9943/
- [NIST] NIST AI 600-1 GenAI profile: https://doi.org/10.6028/NIST.AI.600-1
- [IZA] IZA DP 16781, The Potential of Recommender Systems for Directing Job Search: https://www.iza.org/index.php/publications/dp/16781/the-potential-of-recommender-systems-for-directing-job-search-a-large-scale-experiment

Research proposal, unclassified; no endorsement, award, certification or validated commercial superiority.
