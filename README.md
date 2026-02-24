# lumen-agent

`lumen-agent` is an agentic memory layer for conversations.

It focuses on one core moat:
- extract structured claims from conversation turns
- detect contradictions locally (without an LLM API call)
- persist typed, auditable graph memory with provenance

## Current milestone

This initial milestone includes:
- package scaffold (`graphmem`)
- typed schemas (`Claim`, `ContradictionResult`)
- local contradiction engine:
  - embedding pre-filter (`all-MiniLM-L6-v2`)
  - NLI cross-encoder check (`cross-encoder/nli-deberta-v3-small`)
- runnable proof-of-concept script

## Milestone 2 (current)

- rule-based claim extraction from user + LLM turns
- `ConversationMemory` orchestration:
  - extract claims from turn
  - detect contradictions against graph memory
  - write claims + contradiction edges into graph
- conversation demo script for multi-turn updates

## Quick start

```bash
cd /Users/abhishekdabas/projects/lumen-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
python scripts/proof_of_concept.py
python scripts/conversation_demo.py
```

The first run downloads model weights, which may take a few minutes.

## Project structure

```text
lumen-agent/
├── graphmem/
│   ├── __init__.py
│   ├── conversation.py
│   ├── extractor.py
│   ├── schemas.py
│   ├── nli.py
│   └── graph.py
├── scripts/
│   └── proof_of_concept.py
│   └── conversation_demo.py
├── pyproject.toml
└── README.md
```

## Next milestones

1. Add feedback store (`feedback.py`) with SQLite
2. Add retrieval/context builder for next-turn prompts
3. Add post-session refinement + community detection
4. Add LLM-backed extractor adapter (replace/augment rule-based extractor)
