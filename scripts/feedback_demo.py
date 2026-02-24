"""Demo: record a user correction and inspect stored feedback."""

from graphmem import ConversationMemory


def main() -> None:
    memory = ConversationMemory()

    memory.process_turn(
        user_text="The API response format is XML.",
        llm_text="Yes, the API currently responds in XML by default.",
        session_id="demo-feedback",
        context_id="api",
    )

    record = memory.record_user_correction(
        original_claim="The API response format is XML.",
        corrected_claim="The API response format is JSON.",
        correction_type="factual_error",
        session_id="demo-feedback",
        context_id="api",
        notes="User confirmed current implementation returns JSON.",
    )

    print("Recorded correction:")
    print(f"- id={record.id}")
    print(f"- session={record.session_id}")
    print(f"- type={record.correction_type}")
    print(f"- original={record.original_claim}")
    print(f"- corrected={record.corrected_claim}")

    print("\nRecent corrections:")
    for item in memory.feedback_store.list_corrections(session_id="demo-feedback")[:5]:
        print(
            f"[{item.created_at.isoformat()}] "
            f"{item.correction_type}: {item.original_claim} -> {item.corrected_claim}"
        )


if __name__ == "__main__":
    main()
