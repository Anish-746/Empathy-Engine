from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, TypedDict, cast

from transformers import pipeline


class EmotionPrediction(TypedDict):
    label: str
    score: float


@dataclass(frozen=True)
class EmotionResult:
    label: str
    compound_score: float
    intensity: float


class EmotionAnalyzer:
    def __init__(
        self, classifier: Callable[[str], list[list[EmotionPrediction]]] | None = None
    ) -> None:
        self._classifier = classifier or pipeline(
            "text-classification",
            model="j-hartmann/emotion-english-distilroberta-base",
            top_k=None,
        )

    def detect_emotion(self, text: str) -> EmotionResult:
        if not text or not text.strip():
            return EmotionResult(label="neutral", compound_score=0.0, intensity=0.0)

        predictions = self._classifier(text)[0]
        score_map: dict[str, float] = {}
        for item in predictions:
            item_dict = cast(dict[str, Any], item)
            label = str(item_dict.get("label", "")).lower()
            score = float(item_dict.get("score", 0.0))
            if label:
                score_map[label] = score

        happy_score = score_map.get("joy", 0.0) + score_map.get("surprise", 0.0)
        frustrated_score = (
            score_map.get("anger", 0.0)
            + score_map.get("sadness", 0.0)
            + score_map.get("fear", 0.0)
            + score_map.get("disgust", 0.0)
        )
        neutral_score = score_map.get("neutral", 0.0)

        triad = {
            "happy": happy_score,
            "frustrated": frustrated_score,
            "neutral": neutral_score,
        }
        label, top_score = max(triad.items(), key=lambda pair: pair[1])
        intensity = min(max(top_score, 0.0), 1.0)
        compound_like_score = happy_score - frustrated_score

        return EmotionResult(
            label=label, compound_score=compound_like_score, intensity=intensity
        )
