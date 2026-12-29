# CONTINUUM architecture

## Product boundary

CONTINUUM is a finite-scope research-engineering project. Its goal is to demonstrate evidence-grounded project knowledge extraction, temporal reconstruction, knowledge relationships, secure retrieval design and measurable evaluation. It is not being developed as a production SaaS.

## Core conceptual pipeline

`Authorised source → connector → immutable source/evidence → candidate claim → human review → temporal assertion → entity/relationship model → project-state reconstruction → handover`

Connector and model output is untrusted. Evidence and explicit review govern what may be treated as verified.

## Implemented bounded contexts

- **Project:** project container and knowledge boundary.
- **Source:** imported artifact metadata, external identity, access scope and content hash.
- **Evidence:** excerpt plus source locator.
- **Claim:** candidate assertion with category, owner, confidence and review status.
- **ClaimEvidence:** explicit support/contradiction relationship between claims and evidence.
- **ClaimVersion:** review-transition history.
- **ClaimAssertion:** bitemporal assertion with valid-time and transaction-time intervals, evidence IDs and optional supersession pointer.
- **KnowledgeEntity:** project-scoped canonical entity with normalized identity.
- **EntityRelationship:** typed, project-scoped edge with optional evidence attribution and confidence.
- **AuditEvent:** record of consequential import and review actions.
- **HandoverRecord:** persisted point-in-time handover snapshot.

## Bitemporal semantics

For an assertion, valid time describes when the statement applies in the project domain. Transaction time describes when CONTINUUM considered the assertion recorded/current. The timeline API filters both intervals:

- `valid_from <= valid_at < valid_until` (with an open-ended upper bound when null).
- `recorded_from <= known_at < recorded_until` (with an open-ended upper bound when null).

When a new assertion explicitly supersedes another, the prior assertion's transaction-time interval is closed. Its historical record remains available for queries using an earlier `known_at`.

This is a bitemporal foundation, not an automated inference engine. The system does not infer validity dates from arbitrary GitHub text.

## Knowledge graph semantics

Entities are canonicalized by project, entity type and normalized name. Relationships are typed directed edges and may reference evidence. The API rejects cross-project endpoints and self-relationships. This is a relational graph foundation; a dedicated graph database is intentionally deferred.

## GitHub connector

The first connector accepts a GitHub `owner/repository` identifier or HTTPS repository URL. It fetches repository metadata, README metadata/content, up to 15 recent commits and up to 15 open issues. Pull requests are excluded from the issue list. Imported records become proposed claims. Unchanged content is deduplicated; changed snapshots are retained.

The README link uses GitHub's returned canonical `html_url` and `path`, rather than assuming a root `README.md`.

## Trust and security boundaries

1. Connector/model output is never verified by default.
2. Claims retain source-linked evidence.
3. A claim without supporting evidence cannot be marked verified.
4. Temporal assertions preserve both domain and system time.
5. Graph entities and edges are project-scoped.
6. Current handover recipient and scope fields are descriptive, not authorization controls.

Authentication, tenant isolation, project membership, source-level authorization and permission-aware retrieval are not implemented. Do not use confidential source material. Public GitHub ingestion validates repository identifiers and does not accept arbitrary URLs.

## Not yet implemented

Semantic LLM extraction, precise line/range-level evidence locators for all artifact types, automated contradiction/staleness detection, probabilistic entity resolution and aliases, permission-aware retrieval, indirect information-leakage tests, complete historical project-state reconstruction, database migrations, asynchronous ingestion and comprehensive end-to-end evaluation.
