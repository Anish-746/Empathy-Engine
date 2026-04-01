from app.emotion import EmotionAnalyzer


def _mock_classifier_happy(_: str) -> list[list[dict[str, float | str]]]:
    return [
        [
            {"label": "joy", "score": 0.7},
            {"label": "surprise", "score": 0.1},
            {"label": "neutral", "score": 0.1},
            {"label": "anger", "score": 0.05},
            {"label": "sadness", "score": 0.05},
        ]
    ]


def _mock_classifier_frustrated(_: str) -> list[list[dict[str, float | str]]]:
    return [
        [
            {"label": "joy", "score": 0.05},
            {"label": "neutral", "score": 0.1},
            {"label": "anger", "score": 0.45},
            {"label": "sadness", "score": 0.3},
            {"label": "fear", "score": 0.1},
        ]
    ]


def test_detect_happy() -> None:
    analyzer = EmotionAnalyzer(classifier=_mock_classifier_happy)
    result = analyzer.detect_emotion("This is the best news ever, I am so excited!")
    assert result.label == "happy"
    assert result.intensity >= 0.2


def test_detect_frustrated() -> None:
    analyzer = EmotionAnalyzer(classifier=_mock_classifier_frustrated)
    result = analyzer.detect_emotion("This is terrible and very disappointing.")
    assert result.label == "frustrated"
    assert result.intensity >= 0.2


def test_detect_neutral_for_empty() -> None:
    analyzer = EmotionAnalyzer(classifier=_mock_classifier_happy)
    result = analyzer.detect_emotion("")
    assert result.label == "neutral"
    assert result.intensity == 0.0
