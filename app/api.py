from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.audio_fx import is_ffmpeg_available
from app.service import EmpathyEngineService

app = FastAPI(title="Empathy Engine")
service = EmpathyEngineService()
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")


class SpeakRequest(BaseModel):
    text: str = Field(..., min_length=1)
    emotion_override: str | None = Field(default=None, pattern="^(happy|neutral|frustrated)$")
    output_format: str = Field(default="wav", pattern="^(wav|mp3)$")


@app.get("/health")
def health() -> dict[str, object]:
    return {"status": "ok", "ffmpeg_available": is_ffmpeg_available()}


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return """
<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <title>Empathy Engine Demo</title>
    <style>
      body { font-family: Arial, sans-serif; margin: 2rem; max-width: 800px; }
      textarea { width: 100%; min-height: 120px; margin-bottom: 1rem; }
      button { padding: 0.6rem 1rem; }
      select { margin-left: 0.5rem; }
      pre { background: #f4f4f4; padding: 0.8rem; border-radius: 8px; overflow: auto; }
    </style>
  </head>
  <body>
    <h1>Empathy Engine</h1>
    <p>Enter text, generate expressive speech, and play it instantly.</p>
    <textarea id="text" placeholder="Type text here..."></textarea>
    <div>
      <label for="emotion">Emotion override:</label>
      <select id="emotion">
        <option value="">Auto detect</option>
        <option value="happy">Happy</option>
        <option value="neutral">Neutral</option>
        <option value="frustrated">Frustrated</option>
      </select>
      <label for="format">Format:</label>
      <select id="format">
        <option value="wav">wav</option>
        <option value="mp3">mp3</option>
      </select>
      <button onclick="generate()">Generate Audio</button>
    </div>
    <h3>Result</h3>
    <audio id="player" controls style="width:100%;"></audio>
    <pre id="meta"></pre>
    <script>
      async function generate() {
        const text = document.getElementById("text").value;
        const emotion = document.getElementById("emotion").value;
        const outputFormat = document.getElementById("format").value;
        const payload = { text, output_format: outputFormat };
        if (emotion) payload.emotion_override = emotion;
        const res = await fetch("/speak", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (!res.ok) {
          document.getElementById("meta").textContent = JSON.stringify(data, null, 2);
          return;
        }
        const player = document.getElementById("player");
        player.src = data.audio_file_url;
        player.load();
        document.getElementById("meta").textContent = JSON.stringify(data, null, 2);
      }
    </script>
  </body>
</html>
"""


@app.post("/speak")
def speak(payload: SpeakRequest) -> dict[str, object]:
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text must not be empty.")
    result = service.synthesize(
        text=text, emotion_override=payload.emotion_override, output_format=payload.output_format
    )
    data = result.to_dict()
    output_path = str(data.get("output_path", ""))
    audio_file_name = output_path.split("/")[-1].split("\\")[-1]
    data["audio_file_url"] = f"/outputs/{audio_file_name}"
    return data
