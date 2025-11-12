from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL
import logging

log = logging.getLogger(__name__)

class Embedder:
    _model = None
    @classmethod
    def get(cls):
        if cls._model is None:
            log.info(f"Loading {EMBEDDING_MODEL}")
            cls._model = SentenceTransformer(EMBEDDING_MODEL)
        return cls._model

    @classmethod
    def encode(cls, texts):
        return cls.get().encode(texts, batch_size=16, normalize_embeddings=True)