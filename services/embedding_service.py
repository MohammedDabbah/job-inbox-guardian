from threading import Lock

from sentence_transformers import SentenceTransformer


class EmbeddingService:
    """Lazily load and share one sentence-transformer instance."""

    def __init__(self, model_name):
        self.model_name = model_name
        self._model = None
        self._model_lock = Lock()

    @property
    def loaded(self):
        return self._model is not None

    def _get_model(self):
        if self._model is not None:
            return self._model

        with self._model_lock:
            if self._model is None:
                self._model = SentenceTransformer(
                    self.model_name,
                    device="cpu",
                )

        return self._model

    def encode(self, text_or_texts):
        return self._get_model().encode(
            text_or_texts,
            normalize_embeddings=True,
            show_progress_bar=False,
        )

    def dimension(self):
        return (
            self._get_model()
            .get_sentence_embedding_dimension()
        )
