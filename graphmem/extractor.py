"""Claim extraction from conversational turns.

This milestone ships a lightweight extractor so the pipeline can run end-to-end
without requiring an LLM provider. We can replace this with an LLM-backed
extractor in the next milestone while keeping the same interface.
"""

from __future__ import annotations

import re
from typing import Iterable, List, Literal

from .schemas import Claim, ClaimType


def _split_sentences(text: str) -> list[str]:
    text = text.strip()
    if not text:
        return []
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p and p.strip()]


def _detect_claim_type(sentence: str) -> ClaimType:
    lower = sentence.lower().strip()

    if lower.endswith("?"):
        return ClaimType.QUESTION
    if any(k in lower for k in ("i prefer", "i like", "i dislike", "i want")):
        return ClaimType.PREFERENCE
    if any(
        k in lower
        for k in (
            "we decided",
            "decision",
            "we chose",
            "let's use",
            "we will use",
        )
    ):
        return ClaimType.DECISION
    if any(k in lower for k in ("we need", "must", "cannot", "can't", "constraint")):
        return ClaimType.CONSTRAINT
    if any(k in lower for k in ("goal", "objective", "we want to achieve")):
        return ClaimType.GOAL
    if any(k in lower for k in ("might", "maybe", "possibly", "hypothesis")):
        return ClaimType.HYPOTHESIS
    return ClaimType.FACTUAL


def _is_claim_like(sentence: str) -> bool:
    # Minimal noise filtering for short acknowledgements.
    lower = sentence.lower().strip(" .!?")
    if len(lower) < 6:
        return False
    skip = {"ok", "okay", "thanks", "great", "sure", "noted", "cool", "yes", "no"}
    return lower not in skip


class RuleBasedExtractor:
    """Simple extractor used as default in milestone 2."""

    def extract(
        self,
        text: str,
        *,
        source: Literal["user", "llm", "web_search", "document"],
        turn_id: int,
        session_id: str = "default",
        context_id: str = "default",
    ) -> List[Claim]:
        claims: list[Claim] = []
        for sentence in _split_sentences(text):
            if not _is_claim_like(sentence):
                continue
            claims.append(
                Claim(
                    text=sentence,
                    claim_type=_detect_claim_type(sentence),
                    source=source,
                    turn_id=turn_id,
                    session_id=session_id,
                    context_id=context_id,
                    confidence=0.6 if source == "llm" else 0.7,
                    confidence_basis="stated",
                )
            )
        return claims

    def extract_turn(
        self,
        *,
        user_text: str,
        llm_text: str,
        turn_id: int,
        session_id: str = "default",
        context_id: str = "default",
    ) -> list[Claim]:
        user_claims = self.extract(
            user_text,
            source="user",
            turn_id=turn_id,
            session_id=session_id,
            context_id=context_id,
        )
        llm_claims = self.extract(
            llm_text,
            source="llm",
            turn_id=turn_id,
            session_id=session_id,
            context_id=context_id,
        )
        return list(_dedupe_by_text([*user_claims, *llm_claims]))


def _dedupe_by_text(claims: Iterable[Claim]) -> Iterable[Claim]:
    seen: set[str] = set()
    for claim in claims:
        key = claim.text.strip().lower()
        if key in seen:
            continue
        seen.add(key)
        yield claim
