"""Conversation orchestration: extract -> detect -> update graph."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .extractor import RuleBasedExtractor
from .graph import GraphMemory
from .nli import ContradictionDetector
from .schemas import Claim, ContradictionResult


@dataclass
class ClaimUpdate:
    node_id: str
    claim: Claim
    contradictions: list[ContradictionResult]


@dataclass
class TurnResult:
    turn_id: int
    claims: list[Claim]
    updates: list[ClaimUpdate]

    @property
    def contradiction_count(self) -> int:
        return sum(len(update.contradictions) for update in self.updates)


class ConversationMemory:
    """Stateful manager for processing chat turns into graph memory."""

    def __init__(
        self,
        *,
        extractor: RuleBasedExtractor | None = None,
        detector: ContradictionDetector | None = None,
        graph: GraphMemory | None = None,
    ) -> None:
        self.extractor = extractor or RuleBasedExtractor()
        self.detector = detector or ContradictionDetector()
        self.graph = graph or GraphMemory()
        self._turn_id = 0

    def process_turn(
        self,
        *,
        user_text: str,
        llm_text: str,
        session_id: str = "default",
        context_id: str = "default",
    ) -> TurnResult:
        self._turn_id += 1
        claims = self.extractor.extract_turn(
            user_text=user_text,
            llm_text=llm_text,
            turn_id=self._turn_id,
            session_id=session_id,
            context_id=context_id,
        )

        updates: list[ClaimUpdate] = []
        for claim in claims:
            existing_nodes = list(self.graph.node_text_pairs())
            contradictions = self.detector.detect_against_nodes(claim.text, existing_nodes)

            if contradictions:
                claim.fact_check_status = "disputed"
                claim.nli_checked = True
            else:
                claim.fact_check_status = "verified"
                claim.nli_checked = True

            new_node_id = self.graph.add_claim(claim)

            for contradiction in contradictions:
                self.graph.add_relation(
                    from_id=new_node_id,
                    to_id=contradiction.existing_node_id,
                    rel_type="contradicts",
                    confidence=contradiction.confidence,
                    source="nli",
                )

            updates.append(
                ClaimUpdate(
                    node_id=new_node_id,
                    claim=claim,
                    contradictions=contradictions,
                )
            )

        return TurnResult(turn_id=self._turn_id, claims=claims, updates=updates)

    def list_claim_texts(self) -> List[str]:
        return [text for _, text in self.graph.node_text_pairs()]
