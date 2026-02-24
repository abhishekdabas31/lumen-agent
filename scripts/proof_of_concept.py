"""Quick contradiction detection demo over fixed claims."""

from graphmem import ContradictionDetector


def main() -> None:
    detector = ContradictionDetector(
        similarity_threshold=0.4,
        contradiction_threshold=0.8,
        top_k=10,
    )

    claims = [
        "Python is a dynamically typed language.",
        "Python requires static type declarations for all variables.",
        "The API returns JSON by default.",
        "The API response format is XML.",
        "We use PostgreSQL for the database.",
        "The project uses MySQL as its primary database.",
        "Model performance improves with more training data.",
        "Dataset size has no effect on our model performance.",
    ]

    print("Running local contradiction detection...\n")
    results = detector.detect_pairwise_in_claims(claims)

    if not results:
        print("No contradictions found.")
        return

    for idx, result in enumerate(results, start=1):
        print(
            f"[{idx}] CONTRADICTION score={result['contradiction_score']:.2f} "
            f"sim={result['similarity']:.2f}"
        )
        print(f"    A: {result['claim_a']}")
        print(f"    B: {result['claim_b']}")
        print()


if __name__ == "__main__":
    main()
