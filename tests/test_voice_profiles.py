from app.voice_profiles import get_voice_profile


def test_happy_high_intensity_profile() -> None:
    profile = get_voice_profile("happy", 0.9)
    assert profile.rate_multiplier > 1.0
    assert profile.pitch_shift_semitones > 0


def test_frustrated_medium_intensity_profile() -> None:
    profile = get_voice_profile("frustrated", 0.5)
    assert profile.rate_multiplier < 1.0
    assert profile.pitch_shift_semitones < 0


def test_unknown_label_defaults_to_neutral() -> None:
    profile = get_voice_profile("unknown", 0.8)
    assert profile.rate_multiplier == 1.0
    assert profile.pitch_shift_semitones == 0.0
