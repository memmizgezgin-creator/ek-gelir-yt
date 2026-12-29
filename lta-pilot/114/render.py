from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,random,subprocess
W,H=1280,720;F=24;S=1.5;RW,RH=1920,1080
BG=(241,236,222);INK=(30,39,43);MUT=(93,105,107);METAL=(155,173,177);DARK=(86,106,108);RED=(173,62,38);TEAL=(33,111,113);GOLD=(197,159,85)
fontpath='/System/Library/Fonts/Supplemental/'
def font(n,s):
 size=round(s*S)
 if not __import__('os').environ.get('LTA_PORTABLE_FONTS') and Path(fontpath+n).exists():return ImageFont.truetype(fontpath+n,size)
 if n.startswith('Georgia'):
  f=ImageFont.truetype('fonts/Gelasio.ttf',size);f.set_variation_by_axes([700 if 'Bold' in n else 400]);return f
 path='/usr/share/fonts/truetype/liberation2/LiberationSans-'+('Bold' if 'Bold' in n else 'Regular')+'.ttf'
 if not Path(path).exists():path=path.replace('liberation2','liberation')
 return ImageFont.truetype(path,size)
HEAD=font('Georgia Bold.ttf',50);SUB=font('Georgia.ttf',28);LABEL=font('Arial Bold.ttf',24);SMALL=font('Arial.ttf',19);BIG=font('Georgia Bold.ttf',65)
class SD:
 def __init__(self,im):self._d=ImageDraw.Draw(im)
 def _xy(self,xy):
  if isinstance(xy,(int,float)):return round(xy*S)
  return tuple(self._xy(x) for x in xy)
 def __getattr__(self,n):
  def call(xy,*args,**kw):
   if 'width' in kw:kw['width']=max(1,round(kw['width']*S))
   if 'radius' in kw:kw['radius']=round(kw['radius']*S)
   return getattr(self._d,n)(self._xy(xy),*args,**kw)
  return call
base=Image.new('RGB',(RW,RH),BG);d=SD(base);random.seed(3)
for i in range(16000):
 x=random.randrange(W);y=random.randrange(H);k=random.randrange(-14,7);d.point((x,y),fill=tuple(max(0,min(255,c+k)) for c in BG))
def txt(d,xy,s,f=LABEL,fill=INK,anchor='lt'):d.text(xy,s,font=f,fill=fill,anchor=anchor)
def arrow(d,a,b,c=TEAL,w=4):
 d.line([a,b],fill=c,width=w);q=math.atan2(b[1]-a[1],b[0]-a[0]);l=15;d.polygon([b,(b[0]-l*math.cos(q-.5),b[1]-l*math.sin(q-.5)),(b[0]-l*math.cos(q+.5),b[1]-l*math.sin(q+.5))],fill=c)
def ribbon(d,p,w=22):
 if len(p)<2:return
 d.line(p,fill=INK,width=w+5,joint='curve');d.line(p,fill=METAL,width=w,joint='curve');d.line(p,fill=(224,231,228),width=max(2,w//4),joint='curve')
def spiral(cx,cy,r0,r1,turns,start=-math.pi/2,N=130):
 out=[]
 for i in range(N+1):
  u=i/N;r=r0+(r1-r0)*u;a=start+turns*2*math.pi*u;out.append((cx+r*math.cos(a),cy+r*math.sin(a)))
 return out
def leader(d,xy,target,word,c=INK):
 txt(d,xy,word,LABEL,c);start=(xy[0]+5,xy[1]+28);d.line([start,target],fill=c,width=2);d.ellipse((target[0]-4,target[1]-4,target[0]+4,target[1]+4),fill=c)
def cut(d,t,cx=520,cy=430,scale=1,breaker=False):
 P=lambda x,y:(cx+scale*x,cy+scale*y)
 # moving stock left to right with subtractive step; schematic cross-section
 wp=[P(-340,-52),P(0,-52),P(0,0),P(310,0),P(310,100),P(-340,100)]
 d.polygon(wp,fill=METAL,outline=INK,width=3)
 for i in range(9):
  x=-319+((i*71+t*56)%615);d.line([P(x,59),P(x+18,59)],fill=DARK,width=3)
 arrow(d,P(-298,85),P(-130,85))
 if not breaker:
  tool=[P(0,0),P(155,-185),P(290,-185),P(290,-39)]
  d.polygon(tool,fill=(211,194,158),outline=INK,width=4)
  path=[P(0,0),P(29,-35),P(48,-58)]
  # curve from end of rake contact, tangent up-right, curl back left
  start=P(48,-58);r=88*scale;ang=math.radians(42);cx2=start[0]-r*math.cos(ang);cy2=start[1]-r*math.sin(ang)
  for i in range(1,151):
   a=ang-(i/150)*math.pi*1.12; rr=r*(1+i/600);path.append((cx2+rr*math.cos(a),cy2+rr*math.sin(a)))
  u=min(1,max(.15,(t+.5)/3.2));ribbon(d,path[:max(3,int(len(path)*u))],17)
 else:
  # conceptual groove and raised shoulder; no dimensional prescription or manufacturer geometry
  tool=[P(0,0),P(28,-22),P(62,-47),P(111,-49),P(139,-92),P(180,-125),P(290,-125),P(290,-32)]
  d.polygon(tool,fill=(211,194,158),outline=INK,width=3)
  path=[P(0,0),P(28,-22),P(60,-49),P(99,-51),P(120,-70)]
  start=path[-1];r=50*scale;ang=math.pi/4;c2=(start[0]-r*math.cos(ang),start[1]-r*math.sin(ang))
  for i in range(1,85):
   a=ang-(i/85)*math.pi*1.35;path.append((c2[0]+r*math.cos(a),c2[1]+r*math.sin(a)))
  u=.28+((t%2.1)/2.1)*.72;ribbon(d,path[:max(4,int(len(path)*u))],14)
 d.ellipse((cx-5,cy-5,cx+5,cy+5),fill=RED)
 return P
N=len(Path("script.txt").read_text().splitlines())
D=[]
for i in range(N):
 s=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'voice{i}.aiff']));D.append(math.ceil((s+.4)*F)/F)
TOTAL=sum(D)
def frame(i,t):
 im=base.copy();d=SD(im);txt(d,(60,35),'LOST TOOL ARCHIVE  /  THE CUTTING EDGE',SMALL,TEAL);d.line((60,65,W-60,65),fill=MUT,width=2)
 if i==0:
  txt(d,(60,88),'Why does steel curl?',HEAD);txt(d,(60,157),'A hard metal becomes a flexible ribbon.',SUB)
  d.rounded_rectangle((80,330,450,460),radius=8,fill=METAL,outline=INK,width=4)
  d.line((105,349,420,349),fill=(222,232,229),width=10);txt(d,(265,495),'SOLID STEEL',LABEL,INK,'mt');arrow(d,(470,395),(590,395),TEAL,6)
  p=spiral(885,365,45,177,1.8);u=min(1,max(.12,t/3.5));ribbon(d,p[:int(len(p)*u)],25);txt(d,(890,583),'CONTINUOUS CHIP',LABEL,TEAL,'mt')
 elif i==1:
  txt(d,(60,88),'Metal flows at the edge.',HEAD);txt(d,(60,157),'A narrow region of plastic deformation.',SUB)
  P=cut(d,t,cx=610,cy=462,scale=1.12)
  d.line([P(-95,-52),P(0,0)],fill=RED,width=5);leader(d,(105,250),P(-48,-24),'SHEAR ZONE',RED)
  leader(d,(906,216),P(85,-101),'RAKE FACE');leader(d,(984,453),P(0,0),'CUTTING EDGE',RED)
  txt(d,(250,590),'WORKPIECE MOTION',LABEL,TEAL)
 elif i==2:
  txt(d,(60,88),'A curl can become a problem.',HEAD);txt(d,(60,157),'The chip keeps growing, not always breaking.',SUB)
  P=cut(d,t,cx=460,cy=465,scale=.85)
  # independent stylized chip as tangled ribbon at right
  p=spiral(930,370,38,151,3.2,start=.1);u=min(1,max(.15,t/5));ribbon(d,p[:int(len(p)*u)],15)
  txt(d,(850,550),'LONG CHIP',LABEL,RED);txt(d,(850,582),'Difficult to evacuate',SMALL,MUT)
  txt(d,(110,610),'STRESS  •  HEAT  •  MATERIAL  •  GEOMETRY',LABEL,TEAL)
 elif i==3:
  txt(d,(60,88),'The groove changes the curl.',HEAD);txt(d,(60,157),'Tighter bending can help the chip break.',SUB)
  P=cut(d,t,cx=410,cy=465,scale=.95,breaker=True);leader(d,(600,218),P(113,-48),'CHIP BREAKER',RED)
  arrow(d,(735,400),(815,400),TEAL,5)
  for j in range(5):
   a=(t*50+j*60)%360;cx=920+(j%2)*155;cy=270+(j//2)*115;pts=spiral(cx,cy,32,49,.68,start=math.radians(a),N=60);ribbon(d,pts,15)
  txt(d,(895,605),'SHORTER CHIPS',LABEL,TEAL);txt(d,(70,605),'SCHEMATIC GROOVE',LABEL,MUT)
 elif i==4:
  txt(d,(60,88),'The chip changes thickness.',HEAD);txt(d,(60,157),'The metal deforms as it crosses the shear zone.',SUB)
  P=cut(d,t,cx=520,cy=460,scale=.95)
  d.line([P(-95,-52),P(0,0)],fill=RED,width=5)
  # The arrow shows the incoming layer, not a numerical setting.
  a=P(-225,-52);b=P(-225,0);d.line([a,b],fill=RED,width=3);arrow(d,(a[0],a[1]+13),a,RED,3);arrow(d,(b[0],b[1]-13),b,RED,3)
  leader(d,(100,280),P(-225,-25),'UNCUT LAYER',RED)
  txt(d,(875,240),'AFTER THE CUT',LABEL,TEAL)
  # A separate, schematic enlarged cross-section: thickness differs without implying a universal ratio.
  q=min(1,max(.03,(t-1.0)/2.0));x=910; y=365
  h=int(47+23*q);w=int(225*47/h)
  d.rounded_rectangle((x,y,x+w,y+h),radius=5,fill=METAL,outline=INK,width=3)
  d.line((x+10,y+8,x+w-10,y+8),fill=(224,231,228),width=4)
  arrow(d,(1153,y+10),(1153,y+h),TEAL,3);txt(d,(891,461),'DEFORMED CHIP',LABEL,TEAL)
  txt(d,(110,606),'SAME MATERIAL  •  DIFFERENT SHAPE',LABEL,TEAL)
 elif i==5:
  txt(d,(60,88),'Why can a tighter curl break?',HEAD);txt(d,(60,157),'Bending creates strain across the ribbon.',SUB)
  p1=spiral(350,384,100,158,1.15,start=math.pi,N=150);p2=spiral(912,372,45,91,1.35,start=math.pi,N=150)
  u=min(1,max(.04,t/3.3));ribbon(d,p1[:max(3,int(len(p1)*u))],22)
  v=min(1,max(.04,(t-.8)/3.3));n=max(3,int(len(p2)*v));ribbon(d,p2[:n],22)
  if t>4.5:
   # Schematic fracture: the loose curved piece separates and travels away.
   a=min(1,(t-4.5)/2.0);seg=spiral(1060+75*a,495+30*a,32,49,.55,start=1,N=55);ribbon(d,seg,17);arrow(d,(1010,448),(1077,475),RED,3)
   txt(d,(945,574),'POSSIBLE FRACTURE',LABEL,RED)
  txt(d,(350,585),'WIDE BEND',LABEL,TEAL,'mt');txt(d,(900,534),'TIGHT BEND',LABEL,TEAL,'mt')
  d.line((630,220,630,620),fill=MUT,width=1)
 elif i==6:
  txt(d,(60,88),'The groove has a working range.',HEAD);txt(d,(60,157),'The chip changes when cutting conditions change.',SUB)
  # Small schematic cross-sections use exactly the approved original cut primitive.
  a=cut(d,t,cx=350,cy=460,scale=.67,breaker=False);b=cut(d,t,cx=955,cy=460,scale=.67,breaker=True)
  d.line((630,215,630,610),fill=MUT,width=1)
  txt(d,(110,260),'OPEN CHIP PATH',LABEL,TEAL);txt(d,(735,260),'TIGHTER CHIP PATH',LABEL,TEAL)
  leader(d,(735,320),b(111,-49),'GROOVE',RED)
  txt(d,(210,567),'FEED  •  DEPTH  •  GEOMETRY',LABEL,TEAL)
  txt(d,(695,610),'CONCEPTUAL, NOT CUTTING DATA',SMALL,MUT)
 elif i==7:
  txt(d,(60,88),'The chip must escape.',HEAD);txt(d,(60,157),'Inside a hole, the exit path is limited.',SUB)
  # Boring cross-section: two separate walls, stationary boring bar, moving short chips.
  d.rounded_rectangle((100,245,1145,550),radius=18,fill=METAL,outline=INK,width=3)
  d.rectangle((270,305,1148,490),fill=BG)
  d.line((270,305,1145,305),fill=INK,width=3);d.line((270,490,1145,490),fill=INK,width=3)
  d.polygon([(318,450),(1145,420),(1145,460),(318,478)],fill=(211,194,158),outline=INK,width=3);d.polygon([(280,465),(322,445),(332,477)],fill=GOLD,outline=INK,width=3)
  d.ellipse((278,462,290,474),fill=RED)
  for j in range(5):
   x=352+(t*56+j*170)%760;y=367+10*math.sin(t*2+j);pts=spiral(x,y,21,34,.68,start=(t+j)*1.6,N=55);ribbon(d,pts,12)
  arrow(d,(570,330),(1020,330),TEAL,5);txt(d,(755,287),'CHIP EVACUATION',LABEL,TEAL,'mt');leader(d,(105,584),(285,469),'CUTTING EDGE',RED)
  txt(d,(765,568),'BORING BAR',LABEL,INK)
 if i>=8:extra_scene(im,d,i,t)
 CUTAWAY_PHOTOS={1:'02.jpg',3:'period-1.jpg',5:'period-2.jpg'}
 if __import__('os').environ.get('LTA_CUTAWAYS') and i in CUTAWAY_PHOTOS and __import__('os').path.exists('photos/'+CUTAWAY_PHOTOS[i]) and 0.35*D[i]<=t<0.35*D[i]+4.0:
  from PIL import ImageOps as _IO
  im.paste(_IO.fit(Image.open('photos/'+CUTAWAY_PHOTOS[i]).convert('RGB'),(RW,RH)),(0,0))
  ImageDraw.Draw(im).rectangle((0,RH-90,RW,RH),fill=BG)
 d.line((60,662,W-60,662),fill=MUT,width=1)
 photo_on=(i in CUTAWAY_PHOTOS and 0.35*D[i]<=t<0.35*D[i]+4.0) or i>=8 and ((extra[i-8]['mode'] in CUTAWAYS and 4.8<t<8.5) or (extra[i-8]['mode'].startswith('photo') and t<5.4));txt(d,(60,675),'SOURCE PHOTO' if photo_on else 'SCHEMATIC • NOT TO SCALE',SMALL,MUT);txt(d,(W-60,675),f'{i+1:02d} / {N:02d}',SMALL,MUT,'rt')
 if i==N-1 and t>D[i]-3:txt(d,(W//2,639),'REFERENCE: SECO TOOLS • CHIP FORMATION AND CHIP BREAKING',SMALL,TEAL,'mt')
 d.rectangle((0,714,int(W*(sum(D[:i])+t)/TOTAL),H),fill=TEAL)
 return im
exec(open('extra_visuals.py').read())

def render_one(i):
 import os
 Path('parts').mkdir(exist_ok=True)
 name=f'parts/{i:02d}.mp4'
 if Path(name).exists() and Path(name).stat().st_size>10000:
  try:
   dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',name],stderr=subprocess.DEVNULL))
   if abs(dur-D[i])<.075:return i,'cached'
  except (ValueError,subprocess.CalledProcessError):pass
 dur=D[i]
 p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{RW}x{RH}','-r',str(F),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-threads','2','-pix_fmt','yuv420p',name],stdin=subprocess.PIPE)
 try:
  for n in range(round(dur*F)):
   im=frame(i,n/F)
   if n==round(dur*F*.22) or n==round(dur*F*.69):im.save(f'qa/{i:02d}-{n}.jpg',quality=90)
   p.stdin.write(im.tobytes())
  p.stdin.close();assert p.wait()==0
 except BaseException:p.kill();raise
 return i,'ok'

if __name__=='__main__':
 import sys,concurrent.futures,multiprocessing
 Path('qa').mkdir(exist_ok=True)
 if '--preview' in sys.argv:
  for i in range(N):frame(i,min(4,D[i]/2)).resize((640,360)).save(f'qa/pre-{i:02d}.jpg',quality=90)
  sys.exit(0)
 with concurrent.futures.ProcessPoolExecutor(max_workers=3,mp_context=multiprocessing.get_context('fork')) as pool:
  for result in pool.map(render_one,range(N)):print(result,flush=True)
 Path('parts.txt').write_text(''.join(f"file 'parts/{i:02d}.mp4'\n" for i in range(N)))
 subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','parts.txt','-c','copy','silent.mp4'],check=True)
 # Join the exact per-scene audio durations into a single PCM track, then mux once.
 import wave
 with wave.open('narration.wav','wb') as out:
  out.setparams((1,2,24000,0,'NONE','not compressed'))
  for i,dur in enumerate(D):
   audio=subprocess.check_output(['ffmpeg','-v','error','-i',f'voice{i}.aiff','-af','apad','-t',str(dur),'-ar','24000','-ac','1','-f','s16le','-'])
   out.writeframes(audio)
 subprocess.run(['ffmpeg','-y','-loglevel','error','-i','silent.mp4','-i','narration.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','why-steel-curls-full-approved-style.mp4'],check=True)
 print('FINAL',sum(D),flush=True)
