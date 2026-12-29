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
