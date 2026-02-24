<<<<<<< HEAD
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

## Milestone 3 (current)

- rule-based claim extraction from user + LLM turns
- `ConversationMemory` orchestration:
  - extract claims from turn
  - detect contradictions against graph memory
  - write claims + contradiction edges into graph
- SQLite-backed feedback store (`FeedbackStore`) for user corrections
- correction flow writes training signals + updates graph with `refines` relations
- demo scripts for multi-turn updates and correction logging

## Quick start

```bash
cd /Users/abhishekdabas/projects/lumen-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
python scripts/proof_of_concept.py
python scripts/conversation_demo.py
python scripts/feedback_demo.py
```

The first run downloads model weights, which may take a few minutes.

## Project structure

```text
lumen-agent/
├── graphmem/
│   ├── __init__.py
│   ├── conversation.py
│   ├── extractor.py
│   ├── feedback.py
│   ├── schemas.py
│   ├── nli.py
│   └── graph.py
├── scripts/
│   └── proof_of_concept.py
│   └── conversation_demo.py
│   └── feedback_demo.py
├── pyproject.toml
└── README.md
```

## Next milestones

1. Add retrieval/context builder for next-turn prompts
2. Add post-session refinement + community detection
3. Add LLM-backed extractor adapter (replace/augment rule-based extractor)
4. Add extraction quality metrics over corrections (precision/recall tracking)
=======
# lumen-agent
>>>>>>> origin/main
