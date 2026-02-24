"""Graph storage abstraction (NetworkX-first)."""

from __future__ import annotations

from datetime import datetime
from typing import Iterable
from uuid import uuid4

import networkx as nx

from .schemas import Claim


class GraphMemory:
    """Simple in-memory property graph with claim provenance."""

    def __init__(self) -> None:
        self.G = nx.DiGraph()

    def add_claim(self, claim: Claim) -> str:
        node_id = str(uuid4())
        self.G.add_node(
            node_id,
            text=claim.text,
            claim_type=claim.claim_type.value,
            source=claim.source,
            turn_id=claim.turn_id,
            session_id=claim.session_id,
            context_id=claim.context_id,
            confidence=claim.confidence,
            confidence_basis=claim.confidence_basis,
            is_time_sensitive=claim.is_time_sensitive,
            valid_until=claim.valid_until.isoformat() if claim.valid_until else None,
            nli_checked=claim.nli_checked,
            fact_check_status=claim.fact_check_status,
            created_at=datetime.utcnow().isoformat(),
        )
        return node_id

    def add_relation(
        self,
        from_id: str,
        to_id: str,
        rel_type: str,
        confidence: float = 0.5,
        source: str = "system",
    ) -> None:
        self.G.add_edge(
            from_id,
            to_id,
            type=rel_type,
            confidence=confidence,
            source=source,
            created_at=datetime.utcnow().isoformat(),
        )

    def iter_nodes(self) -> Iterable[tuple[str, dict]]:
        return self.G.nodes(data=True)

    def node_text_pairs(self) -> list[tuple[str, str]]:
        pairs: list[tuple[str, str]] = []
        for node_id, data in self.iter_nodes():
            text = data.get("text")
            if text:
                pairs.append((node_id, str(text)))
        return pairs

    def find_node_ids_by_text(self, text: str) -> list[str]:
        target = text.strip().lower()
        if not target:
            return []
        matches: list[str] = []
        for node_id, data in self.iter_nodes():
            node_text = str(data.get("text", "")).strip().lower()
            if node_text == target:
                matches.append(node_id)
        return matches

    def update_node(self, node_id: str, **attrs: object) -> None:
        if node_id not in self.G:
            return
        for key, value in attrs.items():
            self.G.nodes[node_id][key] = value
