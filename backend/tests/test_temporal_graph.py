from datetime import datetime, timezone, timedelta
from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import (
    Project, Claim, ClaimStatus, ClaimAssertion, KnowledgeEntity, EntityRelationship,
)


def make_db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    return engine


def test_bitemporal_assertion_distinguishes_valid_and_recorded_time():
    engine = make_db()
    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    t1 = datetime(2026, 2, 1, tzinfo=timezone.utc)
    t2 = datetime(2026, 3, 1, tzinfo=timezone.utc)
    with Session(engine) as db:
        db.add(Project(id="p", name="P", description=""))
        db.flush()
        db.add(Claim(id="c", project_id="p", statement="Database decision", category="decision", status=ClaimStatus.proposed))
        db.flush()
        earlier = ClaimAssertion(
            id="a1", claim_id="c", statement="SQLite was in use", status="verified",
            valid_from=t0, valid_until=t2, recorded_from=t1, recorded_until=None, recorded_by="reviewer",
        )
        later = ClaimAssertion(
            id="a2", claim_id="c", statement="PostgreSQL was selected", status="verified",
            valid_from=t2, valid_until=None, recorded_from=t2, recorded_until=None,
            supersedes_assertion_id="a1", recorded_by="reviewer",
        )
        db.add_all([earlier, later])
        db.commit()

        # At the earlier project date, and with knowledge available in February,
        # SQLite is the applicable assertion.
        valid_rows = db.query(ClaimAssertion).join(Claim).filter(
            Claim.project_id == "p",
            ClaimAssertion.valid_from <= t1,
            (ClaimAssertion.valid_until.is_(None) | (ClaimAssertion.valid_until > t1)),
            ClaimAssertion.recorded_from <= t2,
            (ClaimAssertion.recorded_until.is_(None) | (ClaimAssertion.recorded_until > t2)),
        ).all()
        assert [row.statement for row in valid_rows] == ["SQLite was in use"]

        # At the later project date, PostgreSQL is the applicable assertion.
        later_rows = db.query(ClaimAssertion).join(Claim).filter(
            Claim.project_id == "p",
            ClaimAssertion.valid_from <= t2,
            (ClaimAssertion.valid_until.is_(None) | (ClaimAssertion.valid_until > t2)),
            ClaimAssertion.recorded_from <= t2,
            (ClaimAssertion.recorded_until.is_(None) | (ClaimAssertion.recorded_until > t2)),
        ).all()
        assert [row.statement for row in later_rows] == ["PostgreSQL was selected"]
    engine.dispose()


def test_entity_identity_is_project_scoped_and_relationship_is_evidence_ready():
    engine = make_db()
    with Session(engine) as db:
        db.add_all([
            Project(id="p1", name="P1", description=""),
            Project(id="p2", name="P2", description=""),
        ])
        db.flush()
        first = KnowledgeEntity(
            id="e1", project_id="p1", entity_type="component",
            canonical_name="Auth API", normalized_name="auth api",
        )
        second = KnowledgeEntity(
            id="e2", project_id="p1", entity_type="service",
            canonical_name="Identity Service", normalized_name="identity service",
        )
        same_name_other_project = KnowledgeEntity(
            id="e3", project_id="p2", entity_type="component",
            canonical_name="Auth API", normalized_name="auth api",
        )
        db.add_all([first, second, same_name_other_project])
        db.flush()
        edge = EntityRelationship(
            id=str(uuid4()), project_id="p1", source_entity_id="e1",
            target_entity_id="e2", predicate="depends_on", confidence=0.95,
        )
        db.add(edge)
        db.commit()
        assert db.query(KnowledgeEntity).filter_by(project_id="p1").count() == 2
        assert db.query(EntityRelationship).filter_by(project_id="p1").one().predicate == "depends_on"
    engine.dispose()


def test_bitemporal_correction_preserves_what_system_knew_before_correction():
    engine = make_db()
    valid_start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    learned_original = datetime(2026, 2, 1, tzinfo=timezone.utc)
    learned_correction = datetime(2026, 4, 1, tzinfo=timezone.utc)
    valid_query = datetime(2026, 3, 1, tzinfo=timezone.utc)
    with Session(engine) as db:
        db.add(Project(id="p", name="P", description=""))
        db.flush()
        db.add(Claim(id="c", project_id="p", statement="Runtime version", category="context", status=ClaimStatus.proposed))
        db.flush()
        original = ClaimAssertion(
            id="old", claim_id="c", statement="Runtime was Python 3.11", status="verified",
            valid_from=valid_start, valid_until=None, recorded_from=learned_original,
            recorded_until=learned_correction, recorded_by="reviewer",
        )
        corrected = ClaimAssertion(
            id="new", claim_id="c", statement="Runtime was Python 3.12", status="verified",
            valid_from=valid_start, valid_until=None, recorded_from=learned_correction,
            recorded_until=None, supersedes_assertion_id="old", recorded_by="reviewer",
            rationale="A later-discovered deployment record corrected the earlier assertion",
        )
        db.add_all([original, corrected])
        db.commit()

        def visible(known_at):
            return db.query(ClaimAssertion).join(Claim).filter(
                Claim.project_id == "p",
                ClaimAssertion.valid_from <= valid_query,
                (ClaimAssertion.valid_until.is_(None) | (ClaimAssertion.valid_until > valid_query)),
                ClaimAssertion.recorded_from <= known_at,
                (ClaimAssertion.recorded_until.is_(None) | (ClaimAssertion.recorded_until > known_at)),
            ).all()

        assert [row.statement for row in visible(datetime(2026, 3, 1, tzinfo=timezone.utc))] == [
            "Runtime was Python 3.11"
        ]
        assert [row.statement for row in visible(datetime(2026, 5, 1, tzinfo=timezone.utc))] == [
            "Runtime was Python 3.12"
        ]
    engine.dispose()


def test_temporal_and_graph_models_are_registered_in_api_metadata():
    from app.main import app
    expected = {"claim_assertions", "knowledge_entities", "entity_relationships"}
    assert expected.issubset(set(Base.metadata.tables))
    paths = app.openapi()["paths"]
    assert "/api/v1/claims/{claim_id}/assertions" in paths
    assert "/api/v1/projects/{project_id}/timeline" in paths
    assert "/api/v1/projects/{project_id}/graph" in paths
