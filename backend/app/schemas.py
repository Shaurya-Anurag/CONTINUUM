from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from .models import ClaimStatus

class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    description: str
    created_at: datetime

class EvidenceOut(BaseModel):
    id: str
    source_title: str
    excerpt: str
    locator: dict = Field(default_factory=dict)
    observed_at: datetime | None = None

class ClaimOut(BaseModel):
    id: str
    statement: str
    category: str
    status: ClaimStatus
    confidence: float | None
    owner: str | None
    created_at: datetime
    evidence: list[EvidenceOut] = Field(default_factory=list)

class ReviewIn(BaseModel):
    status: ClaimStatus
    reviewer: str = Field(min_length=1, max_length=180)
    note: str | None = Field(default=None, max_length=2000)

class HandoverRequest(BaseModel):
    recipient: str = Field(min_length=1, max_length=180)
    scope: str = Field(default="project", pattern="^(project|engineering|operations)$")

class GitHubImportIn(BaseModel):
    repository: str = Field(min_length=3, max_length=300)

class HandoverOut(BaseModel):
    id: str
    project_id: str
    recipient: str
    scope: str
    generated_at: datetime
    verified: list[ClaimOut]
    needs_review: list[ClaimOut]
    conflicts: list[ClaimOut]
    excluded_count: int = 0

class ClaimVersionOut(BaseModel):
    id: str
    claim_id: str
    version_number: int
    statement: str
    category: str
    status: str
    owner: str | None
    changed_by: str
    change_reason: str | None
    created_at: datetime

class HandoverRecordOut(BaseModel):
    id: str
    project_id: str
    recipient: str
    scope: str
    status: str
    snapshot: dict
    created_by: str
    created_at: datetime
    approved_at: datetime | None


class AssertionCreate(BaseModel):
    statement: str = Field(min_length=1, max_length=4000)
    status: str = Field(default="proposed", pattern="^(proposed|verified|rejected|conflict|superseded)$")
    valid_from: datetime
    valid_until: datetime | None = None
    supersedes_assertion_id: str | None = None
    evidence_ids: list[str] = Field(default_factory=list)
    recorded_by: str = Field(min_length=1, max_length=180)
    rationale: str | None = Field(default=None, max_length=2000)


class EntityCreate(BaseModel):
    entity_type: str = Field(min_length=1, max_length=40)
    canonical_name: str = Field(min_length=1, max_length=240)
    description: str | None = Field(default=None, max_length=2000)
    properties: dict = Field(default_factory=dict)


class RelationshipCreate(BaseModel):
    source_entity_id: str
    target_entity_id: str
    predicate: str = Field(min_length=1, max_length=60)
    evidence_id: str | None = None
    confidence: float | None = Field(default=None, ge=0, le=1)
