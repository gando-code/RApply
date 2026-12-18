# Architecture, Protocol and Covenant Specification

Audience: Engineering teams, independent implementers

**Decision:** Implement a minimal deterministic kernel and independent provider conformance before expanding speculative modules.

## Canonical contract

Objects: Candidate (owner, purpose, evidence refs, preferences, revisions); Employer (identity, role packet, expiry); Evidence (issuer, subject, claim, status, timestamp); Intent (actor, principal, action, recipient, scope, expiry, payload digest); Covenant (human-readable terms, revision, approvals, rights, obligations, remedies, resource bounds); Receipt (transaction key, state, evidence, signature). No protected characteristics in match feature contract. Optional audit data separately authorized.

## State machines

Application: discover -> verify -> clarify -> prepare -> authorize -> reserve -> dispatch -> confirmed/rejected/UNKNOWN -> reconcile. Covenant: draft -> negotiated -> ratified -> active -> disputed/paused (eligible actions) -> resolved/terminated; amendment creates new version with fresh required approvals. Historical validated receipts preserved after revocation; cannot undo delivered data.

## Interfaces

GET /.well-known/nexusapply; POST /v5/intents, /v5/evidence/verify, /v5/matches/resolve, /v5/covenants/compile, /v5/covenants/compose, /v5/mandates/delegate, /v5/resources/reserve, /v5/actions/commit, /v5/actions/reconcile, /v5/receipts/verify, /v5/remedies/coordinate, /v5/regeneration/synthesize, /v5/benefits/evaluate. These proposed paths are not deployed. Use canonical schemas; adapter may implement equivalent earlier version paths.

## Execution contract

Gate = valid actor, scoped recipient/action/payload, version, expiry, revocation state, reviewed policy, fresh sufficient evidence, material approvals, locally atomic resource reservation, compatible interface. Child grant subset of parent actions, recipients, expiry and amount. Use signed canonical digest [JCS], scoped OAuth [RAR, DPoP]; SCITT receipt optional [SCITT]. Authentication and evidence integrity do not imply lawful or true content.

## Non-AI control plane

Deterministic policy evaluator; LLM drafts and parses only; no agent override. Local serializable transactions or compare-and-swap; outbox for external sends; stable idempotency key when honored; otherwise unknown hold. No globally immediate revocation or guaranteed cross-provider atomicity. Conflict, stale or unverified record routes to human/manual process.

## Interop and conformance

TCP profile, OJCP jobs, MCP tools and A2A messages [TCP, OJCP, MCP, A2A]; represent unsupported fields explicitly. Two independently authored clients with schema fixtures; capability manifest; version negotiation and negative tests. Initial stack Python, FastAPI, PostgreSQL, pytest, Hypothesis, TLA+/Z3 research options, local embeddings optional.

## References
- [TCP] HR Open Standards, Trusted Career Profile (Jan 2026): https://www.hropenstandards.org/news/official-release-of-the-trusted-career-profile-tcp
- [OJCP] Open Job Context Protocol, living specification: https://spec.ojcp.dev/
- [MCP] Model Context Protocol: https://modelcontextprotocol.io/
- [A2A] Agent2Agent protocol: https://a2a-protocol.org/
- [JCS] IETF RFC 8785, JSON Canonicalization: https://www.rfc-editor.org/rfc/rfc8785
- [RAR] IETF RFC 9396, OAuth Rich Authorization Requests: https://www.rfc-editor.org/rfc/rfc9396
- [DPoP] IETF RFC 9449, DPoP: https://www.rfc-editor.org/rfc/rfc9449
- [SCITT] IETF RFC 9943, SCITT architecture: https://www.rfc-editor.org/info/rfc9943/
- [VC] W3C, Verifiable Credentials data model 2.0: https://www.w3.org/TR/vc-data-model/
- [VP] OpenID, Verifiable Presentations 1.0: https://openid.net/specs/openid-4-verifiable-presentations-1_0-final.html
- [Accord] Accord Project, Cicero executable agreements: https://accordproject.org/projects/cicero/

Research proposal, unclassified; no endorsement, award, certification or validated commercial superiority.
