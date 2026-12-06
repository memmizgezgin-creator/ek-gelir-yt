"""Voice lab: the same opening read by five described narrator characters (Parler-TTS, Apache 2.0, runs on CPU).

No cloning: each voice comes from a text description, not from a real person's recording.
Writes out/voice-lab/<n>-<name>.mp3. Run on GitHub Actions (voice-lab.yml).
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
from common import speakable, split_sentences  # noqa: E402

TEXT = ("In January of 1929, Time magazine reported a price that sounded like a misprint. "
        "A new material for cutting tools was selling for five hundred dollars a pound. Almost the price of platinum. "
        "And yet, the machinists who tried it did not complain. "
        "Because this grey, unremarkable little tip could cut steel four times faster than anything they had ever held. "
        "It came from a lamp factory in Germany, and it was born from a problem with light bulbs.")

CLEAR = "The recording is very clear and close up, with almost no background noise."
VOICES = [
    ("old-engineer", f"Gary speaks in a deep, gravelly, slightly rough older male voice with a British accent, slowly and deliberately, like a retired engineer remembering. {CLEAR}"),
    ("warm-storyteller", f"Jon speaks in a warm, soft, low-pitched older male voice with a British accent, gently and slowly, full of wonder, like a fireside storyteller. {CLEAR}"),
    ("dramatic-documentary", f"Mike speaks in a rich, resonant, deep male voice with a British accent, with dramatic, expressive intonation and measured pauses, like a documentary narrator. {CLEAR}"),
    ("dry-historian", f"Gary speaks in a calm, dry, low male voice with a British accent, at a moderate pace with a quiet, wry tone, like a museum historian. {CLEAR}"),
    ("storyteller-gravel", f"Gary speaks in a warm, low-pitched older male voice with a slightly gravelly, rough texture and a British accent, gently and calmly, full of wonder, like a retired engineer telling a story by the fire. {CLEAR}"),
    ("bright-presenter", f"Jon speaks in a clear, energetic, medium-pitched male voice with a British accent, quite fast and lively, like a television presenter. {CLEAR}"),
]
MODEL = sys.argv[1] if len(sys.argv) > 1 else "parler-tts/parler-tts-mini-v1.1"
ONLY = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] else []   # e.g. "warm-storyteller,storyteller-gravel"
MAX_WPM, TARGET_WPM = 165, 158   # competitors narrate at 153-169 wpm


def _words(s: str) -> list[str]:
    import re
    return re.findall(r"[a-z']+", s.lower().replace("-", " "))


def _wer(ref: list[str], hyp: list[str]) -> float:
    d = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        prev, d[0] = d[0], i
        for j, h in enumerate(hyp, 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (r != h))
            prev, d[j] = d[j], cur
    return d[-1] / max(1, len(ref))


def main() -> None:
    from faster_whisper import WhisperModel
    asr = WhisperModel("base.en", device="cpu", compute_type="int8")

    def heard(audio: np.ndarray, sr: int) -> list[str]:
        x = np.interp(np.linspace(0, len(audio), int(len(audio) * 16000 / sr), endpoint=False),
                      np.arange(len(audio)), audio).astype(np.float32)
        segs, _ = asr.transcribe(x, beam_size=3)
        return _words(" ".join(s.text for s in segs))

    torch.manual_seed(7)
    model = ParlerTTSForConditionalGeneration.from_pretrained(MODEL)
    tok = AutoTokenizer.from_pretrained(MODEL)
    desc_tok = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)
    sr = model.config.sampling_rate
    out = Path("out/voice-lab") / (MODEL.split("/")[-1] + ("-picked" if ONLY else ""))
    out.mkdir(parents=True, exist_ok=True)
    for n, (name, desc) in enumerate(VOICES, 1):
        if ONLY and name not in ONLY:
            continue
        parts = []
        d = desc_tok(desc, return_tensors="pt")
        failed = 0
        for s in split_sentences(TEXT):
            p = tok(speakable(s), return_tensors="pt")
            ref = _words(speakable(s))
            best, best_wer = None, 9.0
            for attempt in range(6):            # every sentence is listened to; a garbled one is regenerated
                torch.manual_seed(100 * n + attempt)
                audio = model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                                       prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
                a = audio.cpu().numpy().squeeze().astype(np.float32)
                w = _wer(ref, heard(a, sr))
                if w < best_wer:
                    best, best_wer = a, w
                if w <= 0.15:
                    break
            failed += best_wer > 0.25
            parts += [best, np.zeros(int(0.35 * sr), dtype=np.float32)]
            print(f"{name} wer {best_wer:.2f} after {attempt + 1} tries: {s[:40]}", flush=True)
        if failed:
            print(f"{name}: {failed} sentences never came out clean, voice skipped", flush=True)
            continue
        wav = out / f"{n}-{name}.wav"
        full = np.concatenate(parts)
        sf.write(wav, full, sr)
        wpm = len(speakable(TEXT).split()) / (len(full) / sr) * 60
        tempo = TARGET_WPM / wpm if wpm > MAX_WPM else 1.0   # slow a rushed read down, pitch unchanged
        print(f"{name}: {wpm:.0f} wpm, tempo {tempo:.2f}", flush=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af", f"atempo={tempo:.3f},loudnorm=I=-16:TP=-1.5",
                        "-ar", "44100", "-b:a", "160k", str(wav.with_suffix(".mp3"))], check=True)
        wav.unlink()


if __name__ == "__main__":
    main()
