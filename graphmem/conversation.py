"""Conversation orchestration: extract -> detect -> update graph."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .extractor import RuleBasedExtractor
from .feedback import CorrectionRecord, FeedbackStore
from .graph import GraphMemory
from .nli import ContradictionDetector
from .schemas import Claim, ClaimType, ContradictionResult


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
        feedback_store: FeedbackStore | None = None,
    ) -> None:
        self.extractor = extractor or RuleBasedExtractor()
        self.detector = detector or ContradictionDetector()
        self.graph = graph or GraphMemory()
        self.feedback_store = feedback_store or FeedbackStore()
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

    def record_user_correction(
        self,
        *,
        original_claim: str,
        corrected_claim: str,
        correction_type: str = "factual_error",
        session_id: str = "default",
        context_id: str = "default",
        notes: str | None = None,
    ) -> CorrectionRecord:
        record = self.feedback_store.record_correction(
            original_claim=original_claim,
            corrected_claim=corrected_claim,
            correction_type=correction_type,
            session_id=session_id,
            turn_id=self._turn_id,
            context_id=context_id,
            source="user",
            notes=notes,
        )

        original_node_ids = self.graph.find_node_ids_by_text(original_claim)
        corrected_claim_obj = Claim(
            text=corrected_claim,
            claim_type=ClaimType.FACTUAL,
            source="user",
            turn_id=self._turn_id,
            session_id=session_id,
            context_id=context_id,
            confidence=1.0,
            confidence_basis="user_confirmed",
            nli_checked=False,
            fact_check_status="verified",
        )
        corrected_node_id = self.graph.add_claim(corrected_claim_obj)

        for node_id in original_node_ids:
            self.graph.update_node(
                node_id,
                fact_check_status="disputed",
                confidence_basis="user_rejected",
            )
            self.graph.add_relation(
                from_id=corrected_node_id,
                to_id=node_id,
                rel_type="refines",
                confidence=1.0,
                source="user",
            )

        return record
