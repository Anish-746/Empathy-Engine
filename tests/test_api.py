from dataclasses import dataclass

from fastapi.testclient import TestClient

import app.api as api_module


@dataclass
class FakeResult:
    payload: dict[str, object]

    def to_dict(self) -> dict[str, object]:
        return self.payload


class FakeService:
    def synthesize(
        self, text: str, emotion_override: str | None = None, output_format: str = "wav"
    ) -> FakeResult:
        return FakeResult(
            {
                "text": text,
                "emotion": emotion_override or "neutral",
                "compound_score": 0.0,
                "intensity": 0.0,
                "voice_profile": {"rate_multiplier": 1.0, "volume_db": 0.0, "pitch_shift_semitones": 0.0},
                "output_path": f"outputs/fake.{output_format}",
            }
        )


def test_speak_endpoint(monkeypatch) -> None:
    monkeypatch.setattr(api_module, "service", FakeService())
    client = TestClient(api_module.app)
    response = client.post("/speak", json={"text": "Hello world"})
    assert response.status_code == 200
    data = response.json()
    assert data["emotion"] == "neutral"
    assert data["output_path"].endswith(".wav")
    assert data["audio_file_url"].startswith("/outputs/")


def test_speak_validation() -> None:
    client = TestClient(api_module.app)
    response = client.post("/speak", json={"text": ""})
    assert response.status_code == 422


def test_speak_mp3(monkeypatch) -> None:
    monkeypatch.setattr(api_module, "service", FakeService())
    client = TestClient(api_module.app)
    response = client.post("/speak", json={"text": "Hello world", "output_format": "mp3"})
    assert response.status_code == 200
    data = response.json()
    assert data["output_path"].endswith(".mp3")
    assert data["audio_file_url"].endswith(".mp3")


def test_home_page() -> None:
    client = TestClient(api_module.app)
    response = client.get("/")
    assert response.status_code == 200
    assert "Empathy Engine" in response.text
