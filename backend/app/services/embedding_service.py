"""Embedding service for semantic search"""
from typing import List
import hashlib
import re

# Lazy load heavy model
_model = None


def get_model():
    """Return a sentence-transformer model when optional dependencies are available."""
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer("all-MiniLM-L6-v2")
        except (ImportError, OSError):
            _model = False
    return _model


async def get_embedding(text: str) -> List[float]:
    """Generate a 384-dimensional embedding; fall back to a deterministic local vector."""
    model = get_model()
    if model:
        embedding = model.encode(text, convert_to_numpy=True)
        return embedding.tolist()
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    vector = [0.0] * 384
    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        for index in range(0, len(digest), 2):
            position = (digest[index] * 256 + digest[index + 1]) % 384
            vector[position] += 1.0 if digest[index] % 2 else -1.0
    norm = sum(value * value for value in vector) ** 0.5 or 1.0
    return [value / norm for value in vector]


async def get_embeddings(texts: List[str]) -> List[List[float]]:
    """Generate embeddings for multiple texts"""
    model = get_model()
    if model:
        embeddings = model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()
    return [await get_embedding(text) for text in texts]
