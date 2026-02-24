"""Local contradiction detection using embeddings + NLI."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from .schemas import ContradictionResult, ContradictionScore

try:
    from sentence_transformers import CrossEncoder, SentenceTransformer
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "sentence-transformers is required. Install with: pip install sentence-transformers"
    ) from exc


@dataclass
class CandidateNode:
    node_id: str
    text: str
    similarity: float


class ContradictionDetector:
    """Two-stage contradiction detector.

    Stage 1: embedding similarity pre-filter.
    Stage 2: NLI cross-encoder contradiction score.
    """

    def __init__(
        self,
        embedding_model_name: str = "all-MiniLM-L6-v2",
        nli_model_name: str = "cross-encoder/nli-deberta-v3-small",
        similarity_threshold: float = 0.4,
        contradiction_threshold: float = 0.85,
        top_k: int = 10,
    ) -> None:
        self.embedder = SentenceTransformer(embedding_model_name)
        self.nli_model = CrossEncoder(nli_model_name)
        self.similarity_threshold = similarity_threshold
        self.contradiction_threshold = contradiction_threshold
        self.top_k = top_k

    def find_candidates(
        self,
        new_claim: str,
        existing_nodes: Sequence[tuple[str, str]],
    ) -> list[CandidateNode]:
        if not existing_nodes:
            return []

        texts = [text for _, text in existing_nodes]
        node_ids = [node_id for node_id, _ in existing_nodes]

        new_emb = self.embedder.encode([new_claim], normalize_embeddings=True)
        node_embs = self.embedder.encode(texts, normalize_embeddings=True)

        sims = cosine_similarity(new_emb, node_embs)[0]
        top_indices = np.argsort(sims)[-self.top_k :][::-1]

        candidates: list[CandidateNode] = []
        for idx in top_indices:
            sim = float(sims[idx])
            if sim >= self.similarity_threshold:
                candidates.append(
                    CandidateNode(
                        node_id=node_ids[idx],
                        text=texts[idx],
                        similarity=sim,
                    )
                )
        return candidates

    def _score_pair(self, claim_a: str, claim_b: str) -> ContradictionScore:
        # Model output order for this checkpoint is:
        # [contradiction, entailment, neutral]
        raw_scores = self.nli_model.predict([(claim_a, claim_b)])
        s = raw_scores[0]
        return ContradictionScore(
            contradiction=float(s[0]),
            entailment=float(s[1]),
            neutral=float(s[2]),
        )

    def detect_against_nodes(
        self,
        new_claim: str,
        existing_nodes: Sequence[tuple[str, str]],
    ) -> list[ContradictionResult]:
        candidates = self.find_candidates(new_claim, existing_nodes)
        contradictions: list[ContradictionResult] = []

        for candidate in candidates:
            scores = self._score_pair(new_claim, candidate.text)
            if scores.contradiction >= self.contradiction_threshold:
                contradictions.append(
                    ContradictionResult(
                        new_claim=new_claim,
                        existing_claim=candidate.text,
                        existing_node_id=candidate.node_id,
                        similarity=candidate.similarity,
                        confidence=scores.contradiction,
                        scores=scores,
                    )
                )

        contradictions.sort(key=lambda x: x.confidence, reverse=True)
        return contradictions

    def detect_pairwise_in_claims(self, claims: Iterable[str]) -> list[dict]:
        """Utility for quick transcript POC without a graph backend."""
        claim_list = list(claims)
        if len(claim_list) < 2:
            return []

        embeddings = self.embedder.encode(claim_list, normalize_embeddings=True)
        results: list[dict] = []

        for i, claim_a in enumerate(claim_list):
            for j, claim_b in enumerate(claim_list):
                if i >= j:
                    continue

                sim = float(cosine_similarity([embeddings[i]], [embeddings[j]])[0][0])
                if sim < self.similarity_threshold:
                    continue

                scores = self._score_pair(claim_a, claim_b)
                if scores.contradiction >= self.contradiction_threshold:
                    results.append(
                        {
                            "claim_a": claim_a,
                            "claim_b": claim_b,
                            "similarity": sim,
                            "contradiction_score": scores.contradiction,
                            "scores": scores.model_dump(),
                        }
                    )

        results.sort(key=lambda x: x["contradiction_score"], reverse=True)
        return results
