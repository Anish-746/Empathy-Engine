from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class VoiceProfile:
    rate_multiplier: float
    volume_db: float
    pitch_shift_semitones: float


BASE_RATE = 180
BASE_VOLUME = 0.9


def _intensity_bucket(intensity: float) -> str:
    if intensity < 0.35:
        return "low"
    if intensity < 0.7:
        return "medium"
    return "high"


VOICE_PROFILE_MAP: dict[str, dict[str, VoiceProfile]] = {
    "happy": {
        "low": VoiceProfile(
            rate_multiplier=1.1, volume_db=1.0, pitch_shift_semitones=1.0
        ),
        "medium": VoiceProfile(
            rate_multiplier=1.17, volume_db=2.0, pitch_shift_semitones=2.0
        ),
        "high": VoiceProfile(
            rate_multiplier=1.25, volume_db=3.0, pitch_shift_semitones=3.0
        ),
    },
    "frustrated": {
        "low": VoiceProfile(
            rate_multiplier=0.92, volume_db=-0.5, pitch_shift_semitones=-1.0
        ),
        "medium": VoiceProfile(
            rate_multiplier=0.86, volume_db=-1.0, pitch_shift_semitones=-1.5
        ),
        "high": VoiceProfile(
            rate_multiplier=0.8, volume_db=-1.5, pitch_shift_semitones=-2.0
        ),
    },
    "neutral": {
        "low": VoiceProfile(
            rate_multiplier=1.0, volume_db=0.0, pitch_shift_semitones=0.0
        ),
        "medium": VoiceProfile(
            rate_multiplier=1.0, volume_db=0.0, pitch_shift_semitones=0.0
        ),
        "high": VoiceProfile(
            rate_multiplier=1.0, volume_db=0.0, pitch_shift_semitones=0.0
        ),
    },
}


def get_voice_profile(emotion_label: str, intensity: float) -> VoiceProfile:
    emotion_profiles = VOICE_PROFILE_MAP.get(
        emotion_label, VOICE_PROFILE_MAP["neutral"]
    )
    return emotion_profiles[_intensity_bucket(intensity)]
