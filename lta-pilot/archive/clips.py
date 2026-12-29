# Contact sheets of public domain films, then the clips listed in clips.json ([{"id","start","dur","name"}]).
import json, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).parent
IDS = ['Machinis1942', '50254-machine-shop-work-vwr-1', '27174makingcraftsmenvwr', 'SteelASy1936']
want = json.loads((HERE / 'clips.json').read_text()) if (HERE / 'clips.json').exists() else []
ids = sorted({c['id'] for c in want}) or IDS
subprocess.run([sys.executable, str(HERE / 'films.py'), 'fetch', *ids], check=True)
out = HERE / 'films'
out.mkdir(exist_ok=True)
for f in Path('out/films').glob('*-sheet-*.jpg'):
    shutil.copy(f, out / f.name)
shutil.copy('out/films/credits.json', out / 'credits.json')
for c in want:
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(c['start']), '-t', str(c['dur']), '-i', f"out/films/{c['id']}.mp4",
                    '-an', '-vf', 'fps=24,scale=960:-2', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p',
                    str(out / f"{c['name']}.mp4")], check=True)
