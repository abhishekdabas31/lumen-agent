"""Typed domain schemas for graph memory."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Literal, Optional

from pydantic import BaseModel, Field


class ClaimType(str, Enum):
    FACTUAL = "factual"
    PREFERENCE = "preference"
    DECISION = "decision"
    QUESTION = "question"
    HYPOTHESIS = "hypothesis"
    GOAL = "goal"
    CONSTRAINT = "constraint"


class Claim(BaseModel):
    text: str = Field(min_length=1)
    claim_type: ClaimType = ClaimType.FACTUAL

    source: Literal["user", "llm", "web_search", "document"] = "user"
    turn_id: int = 0
    session_id: str = "default"
    context_id: str = "default"

    confidence: float = Field(ge=0.0, le=1.0, default=0.5)
    confidence_basis: str = "stated"

    is_time_sensitive: bool = False
    valid_until: Optional[datetime] = None

    nli_checked: bool = False
    fact_check_status: Literal["pending", "verified", "disputed", "not_checkable"] = (
        "pending"
    )


class ContradictionScore(BaseModel):
    contradiction: float
    entailment: float
    neutral: float


class ContradictionResult(BaseModel):
    new_claim: str
    existing_claim: str
    existing_node_id: str
    similarity: float = Field(ge=-1.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)
    scores: ContradictionScore
