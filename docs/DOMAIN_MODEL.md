# Domain model

## Core records

- `Project` owns source artifacts, claims, audit events and knowledge graph records.
- `Source` records external identity, URI, access scope and content hash.
- `Evidence` stores a bounded excerpt and a locator into a source.
- `Claim` represents a candidate project assertion and review status.
- `ClaimEvidence` links a claim to supporting or contradicting evidence.
- `ClaimVersion` records review-transition snapshots.
- `ClaimAssertion` represents a bitemporal assertion.
- `KnowledgeEntity` represents a project-scoped canonical entity.
- `EntityRelationship` represents a typed directed edge between entities.
- `AuditEvent` records consequential actions.
- `HandoverRecord` preserves a point-in-time handover snapshot.

## Bitemporal assertion model

Each `ClaimAssertion` has two independent time dimensions:

- `valid_from` / `valid_until`: the interval during which the assertion applies in the project domain.
- `recorded_from` / `recorded_until`: the interval during which CONTINUUM considered that assertion to be recorded/current.

A correction can be retroactive in valid time while being recorded later in transaction time. Closing the prior transaction-time interval preserves the earlier system belief for historical queries. `supersedes_assertion_id` records explicit lineage; it does not itself prove semantic equivalence or correctness.

The timeline query takes both `valid_at` and `known_at`. It returns assertions valid at the requested project time, as known at the requested system time.

## Knowledge graph

Entities are unique by project, entity type and normalized canonical name. Relationships are directed and typed, can carry confidence, and may cite an evidence record. The API enforces project boundaries for both endpoints and optional evidence. This is a relational graph implementation; graph storage technology is intentionally kept simple until query workloads justify otherwise.

## Integrity boundaries

- Imported claims remain proposed until human review.
- A claim cannot be verified without linked evidence.
- Temporal assertions are separate from mutable claim review status.
- Supersession preserves the previous assertion's transaction-time history.
- Graph relationships cannot connect entities across projects.
- The current API has no authentication or authorization layer; project scoping is data integrity, not user access control.

## Deferred capabilities

Semantic extraction, automated contradiction detection, stale-knowledge scoring, probabilistic entity resolution, aliases, source-level authorization, permission-aware retrieval, indirect leakage evaluation, automated temporal inference and end-to-end reconstruction benchmarks remain unimplemented.
