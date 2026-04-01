from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from app.audio_fx import apply_audio_effects
from app.emotion import EmotionAnalyzer
from app.tts_engine import TTSEngine
from app.voice_profiles import VoiceProfile, get_voice_profile


@dataclass(frozen=True)
class SynthesisResult:
    text: str
    emotion: str
    compound_score: float
    intensity: float
    voice_profile: dict[str, float]
    output_path: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


class EmpathyEngineService:
    def __init__(self, output_dir: str = "outputs") -> None:
        self._emotion_analyzer = EmotionAnalyzer()
        self._tts_engine = TTSEngine()
        self._output_dir = Path(output_dir)
        self._output_dir.mkdir(parents=True, exist_ok=True)

    def synthesize(
        self, text: str, emotion_override: str | None = None, output_format: str = "wav"
    ) -> SynthesisResult:
        emotion_result = self._emotion_analyzer.detect_emotion(text)
        label = emotion_override or emotion_result.label
        profile = get_voice_profile(label, emotion_result.intensity)

        stem = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid4().hex[:8]}"
        raw_wav = self._output_dir / f"{stem}_raw.wav"
        output_format = output_format.lower().strip()
        if output_format not in {"wav", "mp3"}:
            output_format = "wav"
        final_wav = self._output_dir / f"{stem}.{output_format}"

        self._tts_engine.synthesize_to_wav(
            text=text, profile=profile, output_path=raw_wav
        )
        apply_audio_effects(
            input_wav_path=raw_wav,
            output_path=final_wav,
            pitch_shift_semitones=profile.pitch_shift_semitones,
        )
        if raw_wav.exists():
            raw_wav.unlink()

        return self._build_result(
            text,
            label,
            emotion_result.compound_score,
            emotion_result.intensity,
            profile,
            final_wav,
        )

    @staticmethod
    def _build_result(
        text: str,
        emotion: str,
        compound_score: float,
        intensity: float,
        profile: VoiceProfile,
        output_path: Path,
    ) -> SynthesisResult:
        return SynthesisResult(
            text=text,
            emotion=emotion,
            compound_score=compound_score,
            intensity=intensity,
            voice_profile={
                "rate_multiplier": profile.rate_multiplier,
                "volume_db": profile.volume_db,
                "pitch_shift_semitones": profile.pitch_shift_semitones,
            },
            output_path=str(output_path),
        )
