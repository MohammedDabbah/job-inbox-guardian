from flask import current_app

from services.classification_service import ClassificationService
from services.error_log_service import ErrorLogService
from services.embedding_service import EmbeddingService
from services.notification_service import NotificationService
from services.rag_service import RagService


_instances = {}


def get_embedding_service():
    if "embedding" not in _instances:
        _instances["embedding"] = EmbeddingService(
            model_name=current_app.config[
                "EMBEDDING_MODEL"
            ]
        )

    return _instances["embedding"]


def get_classification_service():
    if "classification" not in _instances:
        _instances["classification"] = ClassificationService(
            embedding_service=get_embedding_service(),
            body_limit=current_app.config[
                "CLASSIFICATION_BODY_LIMIT"
            ],
        )

    return _instances["classification"]


def get_rag_service():
    if "rag" not in _instances:
        _instances["rag"] = RagService(
            qdrant_url=current_app.config[
                "QDRANT_URL"
            ],
            collection_name=current_app.config[
                "QDRANT_COLLECTION"
            ],
            embedding_service=get_embedding_service(),
        )

    return _instances["rag"]


def get_notification_service():
    if "notification" not in _instances:
        _instances["notification"] = NotificationService(
            enabled=current_app.config[
                "NOTIFICATIONS_ENABLED"
            ]
        )

    return _instances["notification"]


def get_error_log_service():
    if "error_log" not in _instances:
        _instances["error_log"] = ErrorLogService()

    return _instances["error_log"]
