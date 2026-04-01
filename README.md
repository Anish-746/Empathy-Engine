# Empathy Engine

## Problem Coverage

- Accepts text input (CLI and API).
- Detects at least 3 emotional states (`happy`, `frustrated`, `neutral`).
- Modulates multiple vocal parameters (`rate`, `volume`, and pitch post-processing).
- Uses explicit emotion-to-voice mapping logic.
- Produces playable audio output (`.wav` and `.mp3`).

## Technologies Used

- Python 3.10+
- FastAPI + Uvicorn
- Hugging Face `transformers` emotion classifier (`j-hartmann/emotion-english-distilroberta-base`)
- pyttsx3 for offline text-to-speech
- pydub + ffmpeg for pitch/audio post-processing
- pytest for tests

## Architecture:

```text
Input (CLI/API) -> Emotion Analyzer -> Voice Profile Mapper -> TTS Engine -> Audio FX -> Output File
```

Core modules:

- `app/emotion.py`: Hugging Face inference + 3-class mapping + intensity score
- `app/voice_profiles.py`: emotion/intensity -> voice parameters
- `app/tts_engine.py`: speech synthesis with rate/volume
- `app/audio_fx.py`: pitch shift + normalization
- `app/service.py`: end-to-end orchestration
- `app/api.py`: REST API + demo web UI
- `app/cli.py`: command-line interface

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

1. Install ffmpeg and ensure it is available in PATH:

```bash
ffmpeg -version
```

## Run

### CLI

```bash
python -m app.cli --text "I am really happy to help you today!"
```

Optional manual override for demo/testing:

```bash
python -m app.cli --text "Please calm down." --emotion-override frustrated
```

MP3 output:

```bash
python -m app.cli --text "Great work team, this is fantastic!" --output-format mp3
```

Generated files are saved in `outputs/`.

### API

```bash
uvicorn app.api:app --reload
```

Endpoints:

- `GET /` demo web UI with textarea + audio player
- `GET /health` service status and ffmpeg availability
- `POST /speak` synthesize expressive speech

Example request:

```json
{
  "text": "This is the best news ever!",
  "output_format": "mp3"
}
```

Example response:

```json
{
  "text": "This is the best news ever!",
  "emotion": "happy",
  "compound_score": 0.79,
  "intensity": 0.79,
  "voice_profile": {
    "rate_multiplier": 1.25,
    "volume_db": 3.0,
    "pitch_shift_semitones": 3.0
  },
  "output_path": "outputs/20260401_120000_ab12cd34.mp3",
  "audio_file_url": "/outputs/20260401_120000_ab12cd34.mp3"
}
```

## Emotion-to-Voice Design

### Emotion classifier design choices

The engine uses a pretrained Hugging Face model: `j-hartmann/emotion-english-distilroberta-base`.
The model returns probabilities for fine-grained labels (`joy`, `anger`, `sadness`, `fear`, `surprise`, `disgust`, `neutral`).

Labels are mapped to 3 operational classes:

- `happy` = `joy + surprise`
- `frustrated` = `anger + sadness + fear + disgust`
- `neutral` = `neutral`

The winning class is chosen by highest aggregate score.
Intensity is the winning class score (`0.0` to `1.0`), used to scale voice modulation strength.

### Voice parameter mapping choices

- `happy`: faster rate, slightly louder, higher pitch
- `frustrated`: slower rate, slightly softer, lower pitch
- `neutral`: baseline values

Intensity scaling logic:

- Low intensity -> subtle changes
- Medium intensity -> moderate changes
- High intensity -> strongest modulation

This keeps behavior simple, explainable, and easy to demonstrate.

## Testing

Run:

```bash
python -m pytest -q
```

Current test coverage includes:

- emotion detection behavior
- voice profile mapping logic
- API route behavior (`/speak` and `/`)

