from __future__ import annotations

from pathlib import Path

import pyttsx3

from app.voice_profiles import BASE_RATE, BASE_VOLUME, VoiceProfile


class TTSEngine:
    def __init__(self, voice_id: str | None = None) -> None:
        self._voice_id = voice_id

    def synthesize_to_wav(
        self, text: str, profile: VoiceProfile, output_path: Path
    ) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        engine = pyttsx3.init()
        if self._voice_id:
            engine.setProperty("voice", self._voice_id)

        rate = int(BASE_RATE * profile.rate_multiplier)
        engine.setProperty("rate", rate)
        engine.setProperty(
            "volume", min(max(BASE_VOLUME + (profile.volume_db / 20.0), 0.0), 1.0)
        )

        engine.save_to_file(text, str(output_path))
        engine.runAndWait()
        engine.stop()
