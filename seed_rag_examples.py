# seed_rag_examples.py

import sys

from rag_examples import RAG_EXAMPLES
from config import Config
from services.embedding_service import EmbeddingService
from services.rag_service import RagService


QDRANT_URL = Config.QDRANT_URL
COLLECTION_NAME = Config.QDRANT_COLLECTION
EMBEDDING_MODEL = Config.EMBEDDING_MODEL


def create_rag_service() -> RagService:
    return RagService(
        qdrant_url=QDRANT_URL,
        collection_name=COLLECTION_NAME,
        embedding_service=EmbeddingService(
            EMBEDDING_MODEL
        ),
    )


def store_examples(rag_service: RagService) -> tuple[int, int]:
    stored_count = 0
    failed_count = 0

    for index, example in enumerate(
        RAG_EXAMPLES,
        start=1,
    ):
        try:
            point_id = rag_service.store_review(
                message_id=example["message_id"],
                email_text=example["email_text"],
                category=example["category"],
                review_notes=example.get(
                    "review_notes",
                    "",
                ),
            )

            stored_count += 1

            print(
                f"[{index:02}/{len(RAG_EXAMPLES)}] "
                f"[OK] "
                f"{example['message_id']} "
                f"→ {example['category']} "
                f"→ {point_id}"
            )

        except Exception as exc:
            failed_count += 1

            print(
                f"[{index:02}/{len(RAG_EXAMPLES)}] "
                f"[ERROR] "
                f"{example['message_id']}: {exc}",
                file=sys.stderr,
            )

    return stored_count, failed_count


def main() -> None:
    print("Starting RAG example seeding")
    print(f"Qdrant URL: {QDRANT_URL}")
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Embedding model: {EMBEDDING_MODEL}")
    print(f"Examples: {len(RAG_EXAMPLES)}")
    print()

    rag_service = create_rag_service()

    try:
        rag_service.ensure_collection()
    except Exception as exc:
        print(
            f"Could not prepare Qdrant collection: {exc}",
            file=sys.stderr,
        )
        raise SystemExit(1) from exc

    stored_count, failed_count = store_examples(
        rag_service
    )

    print()
    print("Seeding completed")
    print(f"Stored: {stored_count}")
    print(f"Failed: {failed_count}")

    if failed_count > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
