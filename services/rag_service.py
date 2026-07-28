import hashlib
from functools import lru_cache

from qdrant_client import QdrantClient, models


class RagService:
    def __init__(
        self,
        qdrant_url,
        collection_name,
        embedding_service,
    ):
        self.qdrant_url = qdrant_url
        self.collection_name = collection_name
        self.embedding_service = embedding_service

    @property
    def client(self):
        return self._load_client(
            self.qdrant_url
        )

    @staticmethod
    @lru_cache(maxsize=1)
    def _load_client(qdrant_url):
        return QdrantClient(
            url=qdrant_url,
            timeout=5,
        )

    def health(self):
        return self.health_status() == "ready"

    def health_status(self):
        try:
            exists = (
                self.client.collection_exists(
                    self.collection_name
                )
            )

            return (
                "ready"
                if exists
                else "not_initialized"
            )
        except Exception:
            return "unavailable"

    def ensure_collection(self):
        if self.client.collection_exists(
            self.collection_name
        ):
            return

        vector_size = (
            self.embedding_service.dimension()
        )

        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=models.VectorParams(
                size=vector_size,
                distance=models.Distance.COSINE,
            ),
        )

    def create_embedding(self, text):
        vector = self.embedding_service.encode(text)

        return vector.tolist()

    def search(self, query, limit=4):
        self.ensure_collection()

        limit = max(1, min(int(limit), 10))

        result = self.client.query_points(
            collection_name=self.collection_name,
            query=self.create_embedding(query),
            limit=limit,
            score_threshold=0.45,
            with_payload=True,
        )

        examples = []

        for point in result.points:
            payload = point.payload or {}

            examples.append({
                "category": payload.get(
                    "category"
                ),
                "safe_excerpt": payload.get(
                    "safe_excerpt",
                    "",
                ),
                "review_notes": payload.get(
                    "review_notes",
                    "",
                ),
                "similarity": round(
                    float(point.score),
                    4,
                ),
            })

        return examples

    def store_review(
        self,
        message_id,
        email_text,
        category,
        review_notes="",
    ):
        self.ensure_collection()

        message_hash = hashlib.sha256(
            message_id.encode("utf-8")
        ).hexdigest()

        point_id = (
            f"{message_hash[0:8]}-"
            f"{message_hash[8:12]}-"
            f"{message_hash[12:16]}-"
            f"{message_hash[16:20]}-"
            f"{message_hash[20:32]}"
        )

        self.client.upsert(
            collection_name=self.collection_name,
            points=[
                models.PointStruct(
                    id=point_id,
                    vector=self.create_embedding(
                        email_text
                    ),
                    payload={
                        "category": category,
                        "safe_excerpt": (
                            email_text[:500]
                        ),
                        "review_notes": (
                            review_notes[:500]
                        ),
                        "message_hash": (
                            message_hash
                        ),
                    },
                )
            ],
        )

        return point_id
