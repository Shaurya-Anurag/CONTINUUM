# CONTINUUM — The Living Archive

**Project Knowledge Intelligence. Your projects evolve. Their knowledge should survive.**

CONTINUUM is a finite-scope, evidence-grounded project knowledge intelligence system. It aims to reconstruct how a software project evolved, what is currently known, what is uncertain or contradictory, and what a successor needs to understand.

This repository is a research-engineering portfolio project, not a production SaaS. The implementation prioritizes a complete, testable vertical slice and reproducible evaluation over enterprise deployment, broad connector coverage, or commercial features.

## Implemented foundation

- Next.js App Router, React, TypeScript and custom CSS workspace.
- FastAPI, Pydantic v2, SQLAlchemy 2 and SQLite persistence.
- Project, source, evidence, claim, claim/evidence, audit, claim-version and persistent-handover records.
- Public GitHub ingestion for repository metadata, README, up to 15 recent commits and up to 15 open issues.
- Content-hash deduplication while preserving changed source snapshots.
- Imported records become proposed claims; lexical classification is explicitly heuristic triage.
- Human review with audit events and review-version history.
- Deterministic project-state aggregation and persisted handover snapshots.

## Newly implemented knowledge foundations

- Bitemporal claim assertions distinguish project valid-time from CONTINUUM transaction-time.
- Timeline query accepts both `valid_at` and `known_at`, allowing the system to answer what applied at a project time based on what was recorded by a knowledge time.
- Superseding an assertion closes the prior assertion's transaction-time interval while retaining its historical record.
- Project-scoped canonical entities support normalized identity within an entity type.
- Typed entity relationships support optional evidence attribution and confidence.
- Graph and timeline APIs expose these structures.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/api/v1/projects` | List projects |
| GET | `/api/v1/projects/{id}/summary` | Project metrics |
| GET | `/api/v1/projects/{id}/state` | Deterministic claim aggregation |
| GET | `/api/v1/projects/{id}/claims` | Claims and linked evidence |
| GET | `/api/v1/claims/{id}/versions` | Review history |
| POST | `/api/v1/claims/{id}/assertions` | Record a bitemporal assertion |
| GET | `/api/v1/projects/{id}/timeline?valid_at=...&known_at=...` | Query bitemporal project knowledge |
| POST | `/api/v1/projects/{id}/entities` | Create or resolve a canonical entity |
| POST | `/api/v1/projects/{id}/relationships` | Create a typed entity edge |
| GET | `/api/v1/projects/{id}/graph` | Retrieve project entities and relationships |
| GET | `/api/v1/projects/{id}/sources` | Imported sources |
| GET | `/api/v1/projects/{id}/events` | Audit chronicle |
| GET | `/api/v1/projects/{id}/handovers` | Persisted handover drafts |
| POST | `/api/v1/projects/{id}/sources/github` | Import public GitHub repository |
| POST | `/api/v1/claims/{id}/review` | Review a claim |
| POST | `/api/v1/projects/{id}/handovers` | Generate a handover draft |

## Trust and temporal semantics

1. Connector output is untrusted and imported claims are not verified by default.
2. Claims retain source-linked evidence.
3. A claim without supporting evidence cannot be marked verified.
4. Bitemporal assertions separate when something applied from when the system recorded it.
5. Superseded assertions remain queryable at earlier transaction times.
6. Graph relationships are project-scoped and may cite evidence.
7. A generated handover is a snapshot, not an authorization boundary.

## Explicit limitations

- GitHub ingestion is public-repository only and bounded to README, recent commits and open issues. Pull-request review threads and arbitrary repository files are not ingested.
- Claim extraction is still heuristic lexical triage. No LLM extraction provider or semantic extraction benchmark is implemented.
- The temporal assertion model is a foundation; automated temporal inference and full claim lifecycle reconciliation remain future work.
- Entity canonicalization is normalized-name based. Probabilistic entity resolution and alias management are not implemented.
- Contradiction and stale-knowledge detection are not implemented.
- Authentication, tenant isolation, project membership, source-level authorization and permission-aware retrieval are not implemented. Do not ingest confidential sources or treat handovers as access-controlled.
- Database initialization still uses SQLAlchemy `create_all`; schema migrations are not yet configured.
- The application seeds synthetic demo records when the database has no projects.

## Local development

Backend (Git Bash):

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend (second terminal):

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. API docs: http://localhost:8000/docs.

## Tests

```bash
cd backend
pytest -q
```

From `frontend/`:

```bash
npx tsc --noEmit
npm run build
```

The tests currently cover domain contracts, ingestion persistence/deduplication, temporal assertion semantics, graph persistence and handover snapshots. Run the commands locally and inspect CI before treating the current branch as validated.

## Product objective

The target is a compact, technically deep portfolio system demonstrating evidence provenance, bitemporal data modelling, knowledge graph foundations, permission-aware retrieval research, project-state reconstruction and reproducible evaluation. The project deliberately excludes production SaaS scope.
