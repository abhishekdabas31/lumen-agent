"""Demo: process multi-turn conversation into graph memory."""

from graphmem import ConversationMemory


def print_turn(turn_result) -> None:
    print(f"\n=== Turn {turn_result.turn_id} ===")
    print(f"Claims extracted: {len(turn_result.claims)}")
    print(f"Contradictions found: {turn_result.contradiction_count}")
    for update in turn_result.updates:
        print(f"- [{update.claim.source}] {update.claim.text}")
        if update.contradictions:
            for c in update.contradictions:
                print(
                    "  -> contradicts:"
                    f" \"{c.existing_claim}\" (score={c.confidence:.2f}, sim={c.similarity:.2f})"
                )


def main() -> None:
    memory = ConversationMemory()

    turn1 = memory.process_turn(
        user_text="We use PostgreSQL as our primary database.",
        llm_text="Understood. The project uses PostgreSQL for persistence.",
        session_id="demo",
        context_id="architecture",
    )
    print_turn(turn1)

    turn2 = memory.process_turn(
        user_text="Actually we use MySQL as our primary database.",
        llm_text="Got it, database is MySQL now.",
        session_id="demo",
        context_id="architecture",
    )
    print_turn(turn2)

    print("\nCurrent claim memory:")
    for idx, text in enumerate(memory.list_claim_texts(), start=1):
        print(f"{idx}. {text}")


if __name__ == "__main__":
    main()
