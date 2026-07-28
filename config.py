import os

from dotenv import load_dotenv


load_dotenv()


class Config:
    API_TOKEN = os.getenv(
        "GUARDIAN_API_TOKEN",
        "",
    )

    FLASK_HOST = os.getenv(
        "FLASK_HOST",
        "0.0.0.0",
    )

    FLASK_PORT = int(
        os.getenv("FLASK_PORT", "8787")
    )

    FLASK_DEBUG = (
        os.getenv("FLASK_DEBUG", "false").lower()
        == "true"
    )

    QDRANT_URL = os.getenv(
        "QDRANT_URL",
        "http://127.0.0.1:6333",
    ).rstrip("/")

    QDRANT_COLLECTION = os.getenv(
        "QDRANT_COLLECTION",
        "reviewed_job_emails",
    )

    EMBEDDING_MODEL = os.getenv(
        "EMBEDDING_MODEL",
        (
            "sentence-transformers/"
            "paraphrase-multilingual-MiniLM-L12-v2"
        ),
    )

    CLASSIFICATION_BODY_LIMIT = int(
        os.getenv(
            "CLASSIFICATION_BODY_LIMIT",
            "12000",
        )
    )

    RAG_RESULT_LIMIT = int(
        os.getenv(
            "RAG_RESULT_LIMIT",
            "4",
        )
    )

    NOTIFICATIONS_ENABLED = (
        os.getenv(
            "NOTIFICATIONS_ENABLED",
            "true",
        ).lower()
        == "true"
    )

    @classmethod
    def validate(cls):
        if not cls.API_TOKEN:
            raise RuntimeError(
                "GUARDIAN_API_TOKEN is missing"
            )

        if cls.API_TOKEN.startswith("change_"):
            raise RuntimeError(
                "Replace GUARDIAN_API_TOKEN "
                "with a secure random value"
            )

        if cls.CLASSIFICATION_BODY_LIMIT < 1:
            raise RuntimeError(
                "CLASSIFICATION_BODY_LIMIT must be positive"
            )

        if not 1 <= cls.RAG_RESULT_LIMIT <= 10:
            raise RuntimeError(
                "RAG_RESULT_LIMIT must be between 1 and 10"
            )
