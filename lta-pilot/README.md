# LTA animation pilots

Drawn mechanism scenes with period footage between them. Private pilots: nothing here is part of the publishing pipeline.

- `kit.py` drawing kit (camera, steel strip, labels, archive cards, renderer)
- `r114.py`, `r071.py` scenes; steps start at the sentence times written by `voice.py`
- `archive/` picked stills and film clips, sources in `archive/CREDITS.md`

```
pip install pillow numpy soundfile kokoro-onnx
python3 voice.py 114 <folder with kokoro-v1.0.onnx and voices-v1.0.bin>   # am_michael only
python3 r114.py                     # out/114.mp4
python3 r114.py --stills 2          # one frame every 2 s, for checking
```

## Full-length 071

- `full071_a.py` to `full071_c.py` hold the shots of sections 0-11, `full071_d.py` the archive pictures that interrupt a drawing (`cut()`), `full071.py` renders
- narration text: `scripts/071-atmospheric-railway.md`, claims table: `scripts/071-atmospheric-railway-check.md`

```
python3 voice_full.py 071 <models>              # narration at normal rate
python3 voice_full.py 071 <models> --rate 1.25  # same take, 1.25 times faster; the scenes follow it
python3 full071.py                  # out/071-full.mp4 and work/071full/shots.json, about 14 minutes on 4 cores
python3 full071.py --peek 6 12 30   # single frames, seconds from the start of section 6
```
