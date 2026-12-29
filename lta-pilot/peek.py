# Contact sheet of chosen times: python3 peek.py 114 1.0 5.5 ... (seconds in the finished video)
import sys, importlib, json
import kit
from PIL import Image
v, times = sys.argv[1], [float(x) for x in sys.argv[2:]]
m = importlib.import_module('r' + v)
sys.argv = ['x', '--stills', '1000']
kit.render(v, {'114': 'THE CUTTING EDGE', '071': 'THE ATMOSPHERIC RAILWAY'}[v], m.HEADS, m.draw, kit.HERE / 'out/x.mp4')
ims = [kit.render.frame(int(t * kit.F)).resize((960, 540), Image.LANCZOS) for t in times]
s = Image.new('RGB', (1924, 544 * ((len(ims) + 1) // 2)))
for i, im in enumerate(ims):
    s.paste(im, ((i % 2) * 964, (i // 2) * 544))
s.save(kit.HERE / 'work/peek.jpg', quality=88)
