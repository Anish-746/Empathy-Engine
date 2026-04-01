from __future__ import annotations

from pathlib import Path

from pydub import AudioSegment
from pydub.effects import normalize as pydub_normalize
from pydub.utils import which


def _pitch_shift(sound: AudioSegment, semitones: float) -> AudioSegment:
    if semitones == 0:
        return sound
    new_sample_rate = int(sound.frame_rate * (2.0 ** (semitones / 12.0)))
    shifted = sound._spawn(sound.raw_data, overrides={"frame_rate": new_sample_rate})
    return shifted.set_frame_rate(sound.frame_rate)


def apply_audio_effects(
    input_wav_path: Path,
    output_path: Path,
    pitch_shift_semitones: float = 0.0,
    normalize: bool = True,
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    audio = AudioSegment.from_wav(str(input_wav_path))
    audio = _pitch_shift(audio, pitch_shift_semitones)
    if normalize:
        audio = pydub_normalize(audio)

    output_format = output_path.suffix.replace(".", "").lower() or "wav"
    audio.export(str(output_path), format=output_format)


def is_ffmpeg_available() -> bool:
    return which("ffmpeg") is not None
