"""Review Sentiment Analyzer.

Uses a keyword-based heuristic for lightweight deployment.
Swap to the HuggingFace pipeline version for production with GPU.
"""

import os
import re

# Positive/negative word lists for lightweight sentiment
_POSITIVE = set(
    "amazing awesome beautiful best brilliant charming clean comfortable cozy "
    "delicious delightful elegant excellent exceptional fabulous fantastic friendly "
    "fun generous genuine good gorgeous great happy helpful hidden honest "
    "impressive incredible insane lovely magnificent marvelous nice outstanding "
    "peaceful perfect pleasant polite pretty quality quiet recommend remarkable "
    "romantic secret serene spacious special splendid stunning superb sweet "
    "terrific top tranquil treasure underrated unique vibrant warm welcoming "
    "wonderful worth wow yummy".split()
)

_NEGATIVE = set(
    "awful bad boring broken cheap cold crowded dangerous dark dead dirty "
    "disappointing disgusting dull empty expensive fake filthy gross horrible "
    "ignored lousy mediocre messy nasty noisy nothing overpriced overrated "
    "painful pathetic poor rude rundown scam sketchy slow smelly stale "
    "terrible ugly uncomfortable unfriendly unhelpful unpleasant waste worst".split()
)


def _keyword_sentiment(text: str) -> float:
    words = set(re.findall(r"[a-z]+", text.lower()))
    pos = len(words & _POSITIVE)
    neg = len(words & _NEGATIVE)
    total = pos + neg
    if total == 0:
        return 0.1  # slightly positive default
    return round((pos - neg) / total, 4)


def _try_load_pipeline():
    """Try loading HuggingFace pipeline if available."""
    if os.environ.get("USE_ML_MODELS", "").lower() in ("1", "true"):
        try:
            from transformers import pipeline
            return pipeline(
                "sentiment-analysis",
                model="distilbert-base-uncased-finetuned-sst-2-english",
                truncation=True,
                max_length=512,
            )
        except Exception:
            pass
    return None


_pipeline = None
_pipeline_loaded = False


def _get_pipeline():
    global _pipeline, _pipeline_loaded
    if not _pipeline_loaded:
        _pipeline = _try_load_pipeline()
        _pipeline_loaded = True
    return _pipeline


def analyze_sentiment(text: str) -> float:
    """Analyze sentiment of review text.
    Returns a score between -1.0 (very negative) and 1.0 (very positive).
    """
    if not text or not text.strip():
        return 0.0

    pipe = _get_pipeline()
    if pipe:
        result = pipe(text)[0]
        score = result["score"]
        if result["label"] == "NEGATIVE":
            score = -score
        return round(score, 4)

    return _keyword_sentiment(text)


def analyze_batch(texts: list[str]) -> list[float]:
    """Analyze sentiment for multiple texts."""
    if not texts:
        return []

    pipe = _get_pipeline()
    if pipe:
        results = pipe(texts, truncation=True, max_length=512, batch_size=16)
        scores = []
        for result in results:
            score = result["score"]
            if result["label"] == "NEGATIVE":
                score = -score
            scores.append(round(score, 4))
        return scores

    return [_keyword_sentiment(t) for t in texts]
