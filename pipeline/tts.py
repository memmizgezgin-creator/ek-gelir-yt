"""Narration: Kokoro (open source, runs locally on CPU, free). One engine, one voice, no fallback.

Writes out/<id>/narration.wav, out/<id>/timeline.json and out/<id>/<id>.srt.
Every sentence is synthesized separately so subtitle timings are exact.
"""
from __future__ import annotations

import argparse
import subprocess

import numpy as np
import soundfile as sf

from common import MODELS, OUT, find_script, log, parse_script, save_json, speakable, split_sentences, fail

SR = 24000
# One narrator for every video (Murat, 2026-12-29): Kokoro am_michael alone, no blend and no second engine,
# so the voice cannot differ between videos. The script's "voice:" and "speed:" keys are ignored.
NARRATOR = "am_michael"
LANG = "en-us"
BASE_SPEED = 0.95
# Delivery pace for every video (Murat, 2026-12-29): each sentence is time-stretched by this factor (ffmpeg atempo),
# same pitch, pauses keep their length. Not Kokoro's own speed setting, which is not linear (1.25 gave 1.18).
TEMPO = 1.25
PAUSE_SENT = 0.25           # normal sentence break
PAUSE_BEFORE_PUNCH = 0.55   # before a short line (8 words or fewer), so it lands
PAUSE_QUESTION = 0.7
PAUSE_PAR = 0.55
MASTER = ("highpass=f=70,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,"
          "deesser=i=0.3,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200:makeup=2")
PAUSE_SECTION = 1.6
LEAD_IN = 1.0


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def wrap_caption(text: str, width: int = 42) -> list[str]:
    """Split a sentence into caption chunks of at most two lines."""
    words, lines, line = text.split(), [], ""
    for w in words:
        if len(line) + len(w) + 1 > width and line:
            lines.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    if line:
        lines.append(line)
    return ["\n".join(lines[i:i + 2]) for i in range(0, len(lines), 2)]


def stretch(audio: np.ndarray) -> np.ndarray:
    """TEMPO times faster at the same pitch."""
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", f"atempo={TEMPO}", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                       input=audio.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.float32)


def sentence_speed(sent: str) -> float:
    """Short punch lines a bit slower, long ones a bit quicker."""
    n = len(sent.split())
    return BASE_SPEED * (0.94 if n <= 8 else 1.02 if n >= 18 else 1.0)


def pause_after(sent: str, nxt: str) -> float:
    if sent.endswith("?"):
        return PAUSE_QUESTION
    return PAUSE_BEFORE_PUNCH if nxt and len(nxt.split()) <= 8 else PAUSE_SENT


def master(audio: np.ndarray) -> np.ndarray:
    """EQ, de-ess and gentle compression. Keeps the length, so the sentence timings stay exact."""
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", MASTER, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                       input=audio.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.float32)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    build(ap.parse_args().vid)


def build(vid: str) -> None:
    from kokoro_onnx import Kokoro

    script = parse_script(find_script(vid))
    model = MODELS / "kokoro-v1.0.onnx"
    voices = MODELS / "voices-v1.0.bin"
    if not model.exists() or not voices.exists():
        fail("Kokoro model files missing in models/ (run pipeline/get_models.sh)")
    kokoro = Kokoro(str(model), str(voices))

    out_dir = OUT / script.vid
    out_dir.mkdir(parents=True, exist_ok=True)
    chunks: list[np.ndarray] = [np.zeros(int(LEAD_IN * SR), dtype=np.float32)]
    t = LEAD_IN
    timeline = {"sections": [], "sentences": [], "sample_rate": SR}
    cues: list[tuple[float, float, str]] = []

    for sec in script.sections:
        sec_start = t
        for pi, par in enumerate(sec.paragraphs):
            sents = split_sentences(par)
            for si, sent in enumerate(sents):
                audio, sr = kokoro.create(speakable(sent), voice=NARRATOR, speed=sentence_speed(sent), lang=LANG)
                if sr != SR:
                    fail(f"unexpected sample rate {sr}")
                audio = stretch(audio)
                dur = len(audio) / SR
                parts = wrap_caption(sent)
                total_chars = sum(len(p) for p in parts)
                ct = t
                for p in parts:
                    pd = dur * len(p) / total_chars
                    cues.append((ct, ct + pd, p))
                    ct += pd
                timeline["sentences"].append({"section": sec.index, "start": round(t, 3),
                                              "end": round(t + dur, 3), "text": sent})
                chunks.append(audio)
                t += dur
                gap = np.zeros(int(pause_after(sent, sents[si + 1] if si + 1 < len(sents) else "") * SR), dtype=np.float32)
                chunks.append(gap)
                t += len(gap) / SR
            if pi < len(sec.paragraphs) - 1:
                chunks.append(np.zeros(int(PAUSE_PAR * SR), dtype=np.float32))
                t += PAUSE_PAR
        chunks.append(np.zeros(int(PAUSE_SECTION * SR), dtype=np.float32))
        t += PAUSE_SECTION
        timeline["sections"].append(
            {"index": sec.index, "title": sec.title, "images": sec.image_keys,
             "start": round(sec_start, 3), "end": round(t, 3)}
        )
        log(f"tts section {sec.index} '{sec.title}' {t - sec_start:.1f}s")

    audio = master(np.concatenate(chunks))
    peak = float(np.max(np.abs(audio))) or 1.0
    audio = (audio / peak * 0.89).astype(np.float32)
    sf.write(out_dir / "narration.wav", audio, SR)
    timeline["duration"] = round(len(audio) / SR, 3)
    save_json(out_dir / "timeline.json", timeline)

    with open(out_dir / f"{script.vid}.srt", "w", encoding="utf-8") as f:
        for i, (a, b, txt) in enumerate(cues, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n")
    log(f"narration {timeline['duration'] / 60:.1f} min, {len(cues)} captions, {script.word_count} words")


if __name__ == "__main__":
    main()
