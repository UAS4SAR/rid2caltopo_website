"""Per-sentence text-to-speech with exact silences and sentence timings (macOS `say` + ffmpeg).

synthesize() writes one AIFF per scene and returns [(start, end, text)] in seconds from the
start of that audio, so captions can be timed per sentence. Results are cached next to the
audio (<audio>.json) and reused only when the narration text, rate and pause settings match.
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import wave
from pathlib import Path

import pacing

SAMPLE_RATE = 22050
_MARK = re.compile(r"\s*(\|\|?)\s*")
# Not after a single capital + period, so "U.S.G.S. Scanned Topo" stays one sentence.
_SENTENCE = re.compile(r"(?<=[.!?])(?<!\b[A-Z]\.)\s+")


def parse(narration: str) -> list[tuple[str, int]]:
    """Narration text -> [(sentence, pause_after_ms)] (the last pause is always 0)."""
    pieces = _MARK.split(" ".join(narration.split()))
    out: list[tuple[str, int]] = []
    # pieces: text, marker, text, marker, ..., text
    for i in range(0, len(pieces), 2):
        text = pieces[i].strip()
        marker = pieces[i + 1] if i + 1 < len(pieces) else ""
        sentences = [s for s in _SENTENCE.split(text) if s]
        for j, sentence in enumerate(sentences):
            if j < len(sentences) - 1:
                pause = pacing.PAUSE_SENTENCE_MS
            elif marker == "||":
                pause = pacing.PAUSE_CONTEXT_MS
            elif marker == "|":
                pause = pacing.PAUSE_STEP_MS
            else:
                pause = pacing.PAUSE_SENTENCE_MS
            out.append((sentence, pause))
    if out:
        out[-1] = (out[-1][0], 0)
    return out


def _say_pcm(text: str, rate: int, voice: str) -> bytes:
    with tempfile.TemporaryDirectory() as tmp:
        aiff = Path(tmp) / "s.aiff"
        subprocess.run(["say", "-v", voice, "-r", str(rate), "-o", str(aiff), "-f", "-"],
                       input=text.encode(), check=True)
        raw = subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-i", str(aiff), "-f", "s16le", "-ac", "1",
             "-ar", str(SAMPLE_RATE), "-"],
            check=True, capture_output=True).stdout
    if len(raw) < SAMPLE_RATE // 10:
        raise RuntimeError(f"Narration produced no usable audio for {text[:50]!r}; run on macOS with the speech service.")
    return raw


def _key(narration: str, rate: int, voice: str) -> dict:
    return {
        "narration": narration, "rate": rate, "voice": voice,
        "pauses": [pacing.PAUSE_SENTENCE_MS, pacing.PAUSE_STEP_MS, pacing.PAUSE_CONTEXT_MS],
    }


def synthesize(narration: str, audio_path: Path, rate: int, voice: str | None = None) -> list[tuple[float, float, str]]:
    voice = voice or pacing.VOICE
    audio_path = Path(audio_path)
    sidecar = audio_path.with_suffix(".json")
    key = _key(narration, rate, voice)
    if audio_path.exists() and sidecar.exists():
        cached = json.loads(sidecar.read_text())
        if cached.get("key") == key:
            return [tuple(t) for t in cached["timings"]]
    data = bytearray()
    timings: list[tuple[float, float, str]] = []
    for sentence, pause_ms in parse(narration):
        pcm = _say_pcm(sentence, rate, voice)
        start = len(data) / 2 / SAMPLE_RATE
        data += pcm
        timings.append((round(start, 3), round(len(data) / 2 / SAMPLE_RATE, 3), sentence))
        data += b"\x00\x00" * int(SAMPLE_RATE * pause_ms / 1000)
    wav_path = audio_path.with_suffix(".wav")
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(bytes(data))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path), "-f", "aiff", str(audio_path)], check=True)
    wav_path.unlink()
    sidecar.write_text(json.dumps({"key": key, "timings": timings}))
    return timings
