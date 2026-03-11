"""Recommendation Engine combining collaborative and content-based filtering.

Uses TF-IDF for lightweight deployment. Set USE_ML_MODELS=true for
sentence-transformer embeddings.
"""

import hashlib
import os
import re
import numpy as np
from collections import Counter
from dataclasses import dataclass
from typing import Optional

from sklearn.metrics.pairwise import cosine_similarity


# ---------- Embedding generation ----------

_USE_ML = os.environ.get("USE_ML_MODELS", "").lower() in ("1", "true")
_st_model = None


def _get_st_model():
    global _st_model
    if _st_model is None and _USE_ML:
        try:
            from sentence_transformers import SentenceTransformer
            _st_model = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception:
            pass
    return _st_model


# Simple TF-IDF-like bag-of-words embedding (no heavy deps)
_VOCAB: dict[str, int] = {}
_EMBED_DIM = 256


def _text_to_tfidf(text: str) -> np.ndarray:
    """Convert text to a lightweight hash-based embedding vector."""
    words = re.findall(r"[a-z]+", text.lower())
    vec = np.zeros(_EMBED_DIM, dtype=np.float32)
    counts = Counter(words)
    for word, count in counts.items():
        idx = int(hashlib.md5(word.encode()).hexdigest(), 16) % _EMBED_DIM
        vec[idx] += count
    norm = np.linalg.norm(vec)
    if norm > 0:
        vec = vec / norm
    return vec


@dataclass
class PlaceEmbeddingInput:
    place_id: str
    name: str
    description: str
    category: str
    tags: list[str]
    city: Optional[str] = None


def generate_place_embedding(place: PlaceEmbeddingInput) -> np.ndarray:
    """Generate embedding for a place."""
    text_parts = [place.name, place.category]
    if place.description:
        text_parts.append(place.description)
    if place.tags:
        text_parts.append(" ".join(place.tags))
    if place.city:
        text_parts.append(place.city)

    combined_text = " | ".join(text_parts)

    model = _get_st_model()
    if model:
        return model.encode(combined_text, normalize_embeddings=True)

    return _text_to_tfidf(combined_text)


def generate_user_profile_embedding(
    liked_place_embeddings: list[np.ndarray],
    weights: Optional[list[float]] = None,
) -> np.ndarray:
    """Build user taste profile by averaging liked place embeddings."""
    dim = 384 if _USE_ML else _EMBED_DIM
    if not liked_place_embeddings:
        return np.zeros(dim)

    if weights:
        weighted = np.average(liked_place_embeddings, axis=0, weights=weights)
    else:
        weighted = np.mean(liked_place_embeddings, axis=0)

    norm = np.linalg.norm(weighted)
    if norm > 0:
        weighted = weighted / norm
    return weighted


def content_based_recommendations(
    user_embedding: np.ndarray,
    candidate_embeddings: np.ndarray,
    candidate_ids: list[str],
    top_k: int = 20,
    exclude_ids: Optional[set[str]] = None,
) -> list[tuple[str, float]]:
    """Rank candidates by cosine similarity to user profile."""
    if len(candidate_embeddings) == 0:
        return []

    similarities = cosine_similarity(
        user_embedding.reshape(1, -1), candidate_embeddings
    )[0]

    scored = list(zip(candidate_ids, similarities))
    if exclude_ids:
        scored = [(pid, s) for pid, s in scored if pid not in exclude_ids]

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_k]


class CollaborativeFilter:
    """SVD-based collaborative filtering."""

    def __init__(self, n_factors: int = 50):
        self.n_factors = n_factors
        self.user_factors: Optional[np.ndarray] = None
        self.item_factors: Optional[np.ndarray] = None
        self.user_index: dict[str, int] = {}
        self.item_index: dict[str, int] = {}

    def fit(self, interactions: list[tuple[str, str, float]]):
        users = sorted(set(uid for uid, _, _ in interactions))
        items = sorted(set(pid for _, pid, _ in interactions))

        self.user_index = {uid: i for i, uid in enumerate(users)}
        self.item_index = {pid: i for i, pid in enumerate(items)}

        matrix = np.zeros((len(users), len(items)))
        for uid, pid, rating in interactions:
            matrix[self.user_index[uid], self.item_index[pid]] = rating

        user_means = np.where(
            matrix.sum(axis=1, keepdims=True) > 0,
            matrix.sum(axis=1, keepdims=True) / np.maximum((matrix > 0).sum(axis=1, keepdims=True), 1),
            0,
        )
        centered = np.where(matrix > 0, matrix - user_means, 0)

        n_factors = min(self.n_factors, min(centered.shape) - 1)
        if n_factors < 1:
            self.user_factors = np.zeros((len(users), 1))
            self.item_factors = np.zeros((len(items), 1))
            return

        U, sigma, Vt = np.linalg.svd(centered, full_matrices=False)
        self.user_factors = U[:, :n_factors] * sigma[:n_factors]
        self.item_factors = Vt[:n_factors, :].T

    def predict(self, user_id: str, top_k: int = 20) -> list[tuple[str, float]]:
        if user_id not in self.user_index or self.user_factors is None:
            return []
        user_vec = self.user_factors[self.user_index[user_id]]
        scores = self.item_factors @ user_vec
        reverse = {v: k for k, v in self.item_index.items()}
        scored = [(reverse[i], float(s)) for i, s in enumerate(scores)]
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]


def hybrid_recommendations(
    content_scores: list[tuple[str, float]],
    collab_scores: list[tuple[str, float]],
    content_weight: float = 0.6,
    collab_weight: float = 0.4,
    top_k: int = 20,
) -> list[tuple[str, float]]:
    """Blend content-based and collaborative filtering scores."""
    all_ids = set(pid for pid, _ in content_scores) | set(pid for pid, _ in collab_scores)
    content_map = dict(content_scores)
    collab_map = dict(collab_scores)

    def normalize(d):
        if not d:
            return {}
        vals = list(d.values())
        mn, mx = min(vals), max(vals)
        rng = mx - mn if mx != mn else 1.0
        return {k: (v - mn) / rng for k, v in d.items()}

    nc = normalize(content_map)
    ncf = normalize(collab_map)

    combined = []
    for pid in all_ids:
        score = nc.get(pid, 0.0) * content_weight + ncf.get(pid, 0.0) * collab_weight
        combined.append((pid, score))

    combined.sort(key=lambda x: x[1], reverse=True)
    return combined[:top_k]
