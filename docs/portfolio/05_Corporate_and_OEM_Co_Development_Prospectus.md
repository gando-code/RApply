# Corporate and OEM Co-Development Prospectus

Audience: ATS vendors, HR technology, workforce platforms, enterprise AI OEMs

**Decision:** Offer an adapter and verification co-development agreement with clearly bounded scope.

## Software OEM integration

Package reference API, SDKs, OJCP adapter, optional MCP/A2A server, test harness and employer-side self-hosted connector. No hardware manufacturing dependency. A laptop/server appliance may be separately evaluated; never imply a hardware BOM is required.

## Illustrative software BOM and NRE

Reference stack: FastAPI, PostgreSQL, OpenAPI, deterministic policy guard, OR-Tools, optional local model, Python test suite. Basic license/dependency scanning and infrastructure usage estimated separately. $25k discovery NRE: design, mapping, fixtures; $75k authorized connector NRE: interface + tests + review; $150k complete 120-day pilot. Cost drivers are staff, external Q/A, maintenance, support and commercial API permissions. No actual quotes or commitments.

## Adapter route

Greenhouse documents job retrieval/submission interfaces [Greenhouse]; employer-authorized credentials required for submission. Indeed and LinkedIn partner agreements/access required [IndeedAPI, LinkedIn]. Begin direct employer/authorized sandbox. No scraping, CAPTCHA bypass, credential sharing, silent application or imitation of proprietary interfaces.

## Joint development term outline

Nonbinding: define background IP; ownership of new implementations by contributor unless negotiated; permissive protocol/reference license; customer remains controller of candidate data as applicable; no exclusive candidate access; no protected-data ranker; mutual confidentiality, security reporting, data handling, milestones, acceptance, termination, change control, support and audit rights. Each party counsel reviews terms.

## Integration economics

Compare before/after duplicate intake, support and recruiter review minutes. Charge for enterprise hosting, verified adapters, managed support or conformance evaluation, not preferential candidate ranking. A commercial forecast requires actual willingness-to-pay interviews and observed deployment costs.

## Sponsor decision

Provide one engineering liaison, API sandbox and non-sensitive data schema. Co-author an acceptance plan and publish reproducible findings when commercial permissions allow.

## References
- [Greenhouse] Greenhouse Job Board API: https://docs.greenhouse.io/job-board
- [IndeedAPI] Indeed Apply partner documentation: https://docs.indeed.com/indeed-apply
- [LinkedIn] LinkedIn Apply Connect API overview: https://learn.microsoft.com/en-us/linkedin/talent/apply-connect/create-apply-connect-jobs
- [TCP] HR Open Standards, Trusted Career Profile (Jan 2026): https://www.hropenstandards.org/news/official-release-of-the-trusted-career-profile-tcp
- [OJCP] Open Job Context Protocol, living specification: https://spec.ojcp.dev/
- [MCP] Model Context Protocol: https://modelcontextprotocol.io/
- [A2A] Agent2Agent protocol: https://a2a-protocol.org/

Research proposal, unclassified; no endorsement, award, certification or validated commercial superiority.
