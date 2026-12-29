# Original episode extensions using the same render primitives, type, palette and paper.
import json
from PIL import Image,ImageDraw
extra=json.load(open('extra.json'))
photo_plan=json.load(open('photo_plan.json'))
photo_cache={}
CUTAWAYS={'lathe':'18','rake':'7','nest':'13','insert':'14','feed':'19','materials':'21','angles':'24','mill':'27','drill':'28','loop':'31'}
BLUE=(45,105,143)

def polyline(d,points,c=INK,w=3):d.line(points,fill=c,width=w,joint='curve')
def smalltag(d,x,y,s,c=TEAL):txt(d,(x,y),s,LABEL,c,'mt')
def grow(d,pts,t,w=18,span=4):
 u=min(1,max(.04,t/span));ribbon(d,pts[:max(3,int(len(pts)*u))],w)
def bcurve(a,b,c,e,N=120):
 out=[]
 for i in range(N+1):
  u=i/N;v=1-u;out.append((v*v*v*a[0]+3*v*v*u*b[0]+3*v*u*u*c[0]+u*u*u*e[0],v*v*v*a[1]+3*v*v*u*b[1]+3*v*u*u*c[1]+u*u*u*e[1]))
 return out

def lathe_view(d,t,mode):
 # End face and side projection; the changing stripe positions make rotation explicit.
 d.rounded_rectangle((160,275,1080,505),radius=60,fill=METAL,outline=INK,width=4)
 d.ellipse((970,275,1120,505),fill=(191,205,202),outline=INK,width=4)
 d.rounded_rectangle((90,252,205,527),radius=12,fill=DARK,outline=INK,width=4)
 d.ellipse((185,275,245,505),fill=METAL,outline=INK,width=3)
 for j in range(6):
  ang=t*2+j*math.pi/3;y=390+102*math.sin(ang);d.line((248,y,1015,y),fill=DARK,width=2)
 for j in range(3):
  a=t*2+j*math.pi*2/3;x=215+23*math.cos(a);y=390+80*math.sin(a);d.ellipse((x-9,y-9,x+9,y+9),fill=INK)
 if mode=='depth':
  d.rectangle((425,275,970,302),fill=GOLD);d.ellipse((970,302,1120,478),outline=RED,width=4)
  arrow(d,(725,217),(725,301),RED,4);smalltag(d,725,198,'RADIAL DEPTH',RED)
 x=800-(t*31)%360
 d.polygon([(x,505),(x+40,475),(x+116,533),(x+128,595),(x+25,595)],fill=(211,194,158),outline=INK,width=4)
 p=bcurve((x+38,485),(x+50,420),(x+111,387),(x+116,440));grow(d,p,t%4.5,17,1.8)
 if mode!='depth':
  arrow(d,(1000,566),(750,566),TEAL,5);smalltag(d,875,608,'AXIAL FEED')
 if mode=='feed':leader(d,(155,558),(x+15,561),'ADVANCE PER REVOLUTION',RED)
 else:smalltag(d,410,222,'ROTATING WORKPIECE')

def section_cut(d,t,mode):
 phase=int(t/5.5)%2; P=cut(d,t%5.5,cx=580+phase*37,cy=460,scale=1.02+phase*.10,breaker=mode in ('groove','short','coolant'))
 if mode=='zoom':
  r=63+5*math.sin(t*3);cx=580+phase*37;d.ellipse((cx-r,460-r,cx+r,460+r),outline=RED,width=4);leader(d,(100,240),P(0,0),'CUTTING EDGE',RED)
 elif mode in ('strain','plane','recap'):
  # Show progressive deformation as grid markings enter the shear zone.
  for x in range(-295,-95,42):
   off=(t*28)%42;d.line([P(x+off,-48),P(x+off,0)],fill=DARK,width=2)
  for yy in (-36,-20,-4):d.line([P(-330,yy),P(-98,yy)],fill=DARK,width=2)
  d.line([P(-102,-52),P(0,0)],fill=RED,width=5)
  for j in range(6):
   q=(t*0.8+j*.15)%1;a=(-91+q*65,-50);b=(-52+q*49,-13);d.line([P(*a),P(*b)],fill=RED,width=2)
  leader(d,(102,240),P(-55,-27),'PRIMARY SHEAR ZONE',RED)
  if mode=='plane':txt(d,(965,263),'IDEALIZED',LABEL,TEAL);txt(d,(965,295),'SHEAR PLANE',LABEL,TEAL)
 elif mode=='rake':
  leader(d,(920,220),P(83,-100),'RAKE FACE');leader(d,(930,520),P(170,-23),'CLEARANCE FACE',RED)
 elif mode=='friction':
  q=min(1,t/3);d.line([P(5,-6),P(90*q,-110*q)],fill=RED,width=7);leader(d,(905,236),P(65,-77),'SLIDING CONTACT',RED)
 elif mode=='heat':
  cx=580+phase*37
  for k in range(4):
   r=15+k*10+4*math.sin(t*3+k);d.ellipse((cx-r,460-r,cx+r,460+r),outline=GOLD if k>1 else RED,width=2)
  arrow(d,P(17,-22),P(75,-113),RED,4);arrow(d,P(100,-55),P(215,-105),RED,4);arrow(d,P(-37,14),P(-116,58),RED,4)
  leader(d,(95,250),P(-25,22),'INTO WORKPIECE',RED);leader(d,(945,255),P(196,-96),'INTO TOOL',RED);smalltag(d,615,206,'WITH THE CHIP',RED)
 elif mode=='flow':leader(d,(900,220),P(54,-66),'CHIP FLOW',TEAL)
 elif mode=='groove':leader(d,(875,205),P(112,-49),'CHIPBREAKER',RED);smalltag(d,705,612,'THE CHIP IS REDIRECTED')
 elif mode=='short':
  for j in range(3):
   xx=930+(t*70+j*94)%210;yy=248+((t*42+j*48)%160);grow(d,spiral(xx,yy,22,32,.65,start=t+j,N=40),t%3,12,1.3)
  smalltag(d,1040,599,'SHORTER CHIPS')
 elif mode=='bue':
  q=(t%5)/5;d.polygon([P(0,0),P(9,-20*q),P(30*q,-32*q),P(12,-5)],fill=RED,outline=INK,width=2);leader(d,(100,250),P(8,-13),'BUILT-UP EDGE',RED)
 elif mode=='coolant':
  d.polygon([(1080,212),(1122,240),(1040,335),(1010,318)],fill=DARK,outline=INK,width=3)
  for j in range(7):
   q=(t*1.7+j*.14)%1;x=1024+(593-1024)*q;y=328+(430-328)*q;d.ellipse((x-4,y-4,x+4,y+4),fill=BLUE)
  arrow(d,(1024,328),(593,430),BLUE,4);leader(d,(100,246),P(0,0),'CUTTING ZONE',RED);smalltag(d,1047,174,'DIRECTED FLUID',BLUE)
 elif mode=='diagnose':
  a=int(t/3.5)%4;names=['MATERIAL','INSERT','FEED / DEPTH','EVACUATION'];targets=[P(-230,38),P(130,-85),P(-120,-50),P(40,-90)]
  leader(d,(100,245),targets[a],names[a],RED);smalltag(d,940,593,'CHECK THE APPLICATION')
 else:leader(d,(940,220),P(65,-78),'CHIP FLOW')
 if mode not in ('groove','short','coolant','diagnose'):smalltag(d,360,603,'WORKPIECE MOTION')

def paired_cut(d,t,mode):
 a=cut(d,t%6,cx=345,cy=465,scale=.65,breaker=False);b=cut(d,(t+.8)%6,cx=950,cy=465,scale=.65,breaker=True)
 d.line((640,210,640,617),fill=MUT,width=1)
 if mode=='angles':
  leader(d,(100,232),a(95,-114),'OPEN RAKE',TEAL);leader(d,(735,232),b(111,-49),'CHIPBREAKER',RED)
 elif mode=='finish':
  smalltag(d,340,244,'LIGHT ENGAGEMENT');smalltag(d,940,244,'DIFFERENT ENGAGEMENT');
  d.line([a(-235,-52),a(-235,-16)],fill=RED,width=5);d.line([b(-235,-52),b(-235,0)],fill=RED,width=8)
 else:smalltag(d,340,245,'OPEN PATH');smalltag(d,940,245,'TIGHTER PATH')
 smalltag(d,640,616,'ILLUSTRATIVE COMPARISON',MUT)

def curls(d,t,mode):
 if mode=='nest':
  for j in range(7):
   ang=j*0.85;cx=630+120*math.cos(ang);cy=396+85*math.sin(ang);p=spiral(cx,cy,34,90,.98,start=ang+t*.09,N=90);grow(d,p,max(.1,t-j*.5),15,4)
  leader(d,(126,254),(530,310),'TANGLED SWARF',RED);smalltag(d,660,605,'UNCONTROLLED EVACUATION',RED)
 elif mode=='long':
  P=cut(d,t%6,cx=350,cy=465,scale=.72);p=spiral(930,390,40,172,3.3,start=.15,N=240);grow(d,p,t%9,19,6);smalltag(d,930,605,'THE FREE END KEEPS GROWING',RED)
 elif mode=='fracture':
  for j,x in enumerate((220,640,1060)):
   p=spiral(x,395,42,110,1.1,start=-1,N=100);grow(d,p,max(0,t-j*1.3),20,3.5);smalltag(d,x,568,('BEND','STRAIN','POSSIBLE BREAK')[j],RED if j==2 else TEAL)
   if j==2 and t>5:
    q=min(1,(t-5)/2);ribbon(d,spiral(x+90+q*50,500+q*20,24,35,.6,N=35),13);arrow(d,(x+50,458),(x+91,480),RED,3)
 elif mode=='curves':
  for x,r0,r1,label in [(350,100,153,'WIDE BEND'),(940,38,86,'TIGHT BEND')]:
   grow(d,spiral(x,390,r0,r1,1.15,N=120),max(1.15,t%7),20,3.5);smalltag(d,x,590,label)
  d.line((640,221,640,620),fill=MUT,width=1)
 else:
  for j in range(5):
   x=180+(t*60+j*228)%1000;y=355+52*math.sin(t*1.4+j);ribbon(d,spiral(x,y,35,52,.67,start=t+j,N=55),18)
  smalltag(d,640,590,'MANAGEABLE CURLED PIECES')

def thickness(d,t):
 P=cut(d,t%6,cx=445,cy=465,scale=.85)
 p=(220,421);arrow(d,(p[0],p[1]),(p[0],p[1]+38),RED,4);leader(d,(110,244),p,'UNCUT LAYER',RED)
 q=min(1,max(0,(t%6-1)/2.5));h=int(42+22*q);w=int(210*42/h);d.rounded_rectangle((865,350,865+w,350+h),radius=5,fill=METAL,outline=INK,width=3);d.line((875,357,865+w-10,357),fill=(224,231,228),width=4);smalltag(d,972,460,'DEFORMED CHIP')
 smalltag(d,640,604,'APPROXIMATELY THE SAME VOLUME',TEAL)

def insert(d,t):
 # Top view and profile, both original conceptual geometry.
 pts=[(290,235),(520,535),(95,535)];d.polygon(pts,fill=(211,194,158),outline=INK,width=5)
 d.ellipse((260,402,335,477),fill=BG,outline=INK,width=3)
 p=[(291,265),(480,517),(135,517),(291,265)];d.line(p,fill=GOLD,width=17,joint='curve');leader(d,(70,212),(290,236),'CUTTING EDGE',RED)
 q=(t%5)/5;d.ellipse((295+q*85-6,304+q*120-6,295+q*85+6,304+q*120+6),fill=RED)
 P=cut(d,t%5,cx=885,cy=465,scale=.68,breaker=True);leader(d,(720,217),P(111,-49),'GROOVE',RED);smalltag(d,305,588,'TOP VIEW');smalltag(d,945,588,'CROSS-SECTION')

def window(d,t):
 arrow(d,(245,565),(1080,565),INK,4);arrow(d,(245,565),(245,227),INK,4)
 pts=[(365,496),(430,407),(558,299),(816,285),(961,390),(856,492),(680,525)];d.polygon(pts,fill=(154,193,181),outline=TEAL,width=4);smalltag(d,670,402,'INTENDED REGION');txt(d,(663,437),'Conceptual only',SUB,INK,'mt')
 x=335+(t*82)%630;y=464-75*math.sin(t*.6);d.ellipse((x-10,y-10,x+10,y+10),fill=RED,outline=INK,width=2)
 smalltag(d,675,603,'FEED');txt(d,(72,221),'DEPTH',LABEL,TEAL);smalltag(d,970,238,'NO NUMERIC SETTINGS',RED)

def forms(d,t,mode):
 for j,(yy,name) in enumerate([(285,'CONTINUOUS'),(420,'SEGMENTED'),(550,'DISCONTINUOUS')]):
  txt(d,(70,yy),name,LABEL,TEAL if j==0 else RED if j==1 else MUT,'lm');p=[(405+k*7,yy+18*math.sin(k*.17+t*.9)) for k in range(110)]
  if j==0:grow(d,p,t%7,19,3.2)
  elif j==1:
   for k in range(0,100,10):
    p2=p[k:k+11];ribbon(d,p2,18);x,y=p2[0];d.polygon([(x,y-9),(x+13,y-25),(x+23,y-8)],fill=METAL,outline=INK)
  else:
   for k in range(0,100,18):ribbon(d,p[k:k+8],18)
 if mode=='segmented':leader(d,(675,345),(756,414),'CONNECTED SEGMENTS',RED)

def bore(d,t,mode):
 if mode=='parting':
  d.rectangle((150,305,1135,565),fill=METAL,outline=INK,width=4);d.rectangle((505,305,760,565),fill=BG);d.line((505,305,505,565),fill=INK,width=4);d.line((760,305,760,565),fill=INK,width=4)
  d.rectangle((586,233,685,498),fill=(211,194,158),outline=INK,width=3);d.polygon([(586,498),(635,555),(685,498)],fill=GOLD,outline=INK,width=3);arrow(d,(638,528),(638,240),TEAL,5)
  for j in range(4):
   yy=500-((t*54+j*70)%260);ribbon(d,spiral(680+26*math.sin(t+j),yy,16,24,.65,N=32),11)
  leader(d,(120,231),(505,389),'GROOVE WALL',RED);smalltag(d,930,235,'LIMITED EXIT PATH');return
 d.rounded_rectangle((100,245,1145,550),radius=18,fill=METAL,outline=INK,width=3);d.rectangle((270,305,1148,490),fill=BG);d.line((270,305,1145,305),fill=INK,width=3);d.line((270,490,1145,490),fill=INK,width=3)
 d.polygon([(318,450),(1145,420),(1145,460),(318,478)],fill=(211,194,158),outline=INK,width=3);d.polygon([(280,465),(322,445),(332,477)],fill=GOLD,outline=INK,width=3)
 for j in range(5):
  x=352+(t*56+j*170)%760;y=367+10*math.sin(t*2+j);ribbon(d,spiral(x,y,21,34,.68,start=(t+j)*1.6,N=55),12)
 arrow(d,(570,330),(1020,330),TEAL,5);smalltag(d,755,286,'CHIP EVACUATION');leader(d,(120,580),(285,469),'CUTTING EDGE',RED)

def milling(d,t,mode):
 d.rectangle((140,432,1125,585),fill=METAL,outline=INK,width=4)
 for x in range(150+int(t*40)%50,1125,50):d.line((x,439,x,580),fill=DARK,width=1)
 cx=635;cy=350;r=147;d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=DARK,outline=INK,width=4)
 for j in range(6):
  a=t*1.8+j*math.pi/3;p=[(cx+rr*math.cos(a+da),cy+rr*math.sin(a+da)) for rr,da in [(r-17,-.16),(r+11,-.14),(r+16,.13),(r-17,.17)]];d.polygon(p,fill=GOLD,outline=INK,width=3)
  if math.sin(a)>.58:
   x=cx+r*math.cos(a);y=cy+r*math.sin(a);q=bcurve((x,y),(x+35,y-30),(x+80,y-60),(x+70,y-100),40);grow(d,q,t%3,13,1.1)
 d.ellipse((cx-30,cy-30,cx+30,cy+30),fill=METAL,outline=INK,width=3);arrow(d,(155,403),(380,403),TEAL,5);smalltag(d,270,367,'WORKPIECE FEED');leader(d,(865,215),(770,308),'ROTATING TEETH',RED)
 if mode=='millchip':smalltag(d,950,600,'EACH TOOTH ENGAGES AND LEAVES')

def drilling(d,t,mode):
 d.rectangle((160,320,1120,578),fill=METAL,outline=INK,width=4);d.rectangle((493,320,767,561),fill=BG);d.line((493,320,493,563),fill=INK,width=3);d.line((767,320,767,563),fill=INK,width=3)
 d.polygon([(536,211),(723,211),(723,482),(630,550),(536,482)],fill=DARK,outline=INK,width=4)
 for j in range(2):
  for y in range(212,482,4):
   a=y*.023+t*2+j*math.pi
   if math.cos(a)>0:d.line([(630+85*math.sin(a),y),(630+85*math.sin(a+.092),y+4)],fill=(224,231,228),width=18)
 for j in range(3):
  y=478-((t*49+j*90)%255);x=630+82*math.sin(y*.023+t*2);ribbon(d,spiral(x,y,17,26,.65,N=35),11)
 arrow(d,(855,465),(855,245),TEAL,5);leader(d,(875,216),(705,284),'FLUTES',RED);smalltag(d,945,493,'CHIPS EXIT');smalltag(d,630,610,'DRILL POINT')

def show_photo(d,im,t,idx):
 r=photo_plan[idx]
 if idx not in photo_cache:photo_cache[idx]=Image.open(r['file']).convert('RGB')
 pic=photo_cache[idx]; pw,ph=pic.size;s=min(1040/pw,380/ph)*(1+.018*t);p=pic.resize((int(pw*s*S),int(ph*s*S)),Image.Resampling.LANCZOS);im.paste(p,((int(1280*S)-p.width)//2,int(209*S)));credit=' '.join(r['credit'].split());txt(d,(640,612),credit[:108],SMALL,MUT,'mt')

def photo(d,im,t,mode):
 idx={'photo1':'2','photo2':'12','photo3':'17'}[mode];r=photo_plan[idx]
 if idx not in photo_cache:photo_cache[idx]=Image.open(r['file']).convert('RGB')
 if t<5.4:
  # Source photo embedded in the same paper styling, an intentional five-second cutaway.
  pic=photo_cache[idx]; pw,ph=pic.size;s=min(1040/pw,380/ph)*(1+.025*t);p=pic.resize((int(pw*s*S),int(ph*s*S)),Image.Resampling.LANCZOS);im.paste(p,((int(1280*S)-p.width)//2,int(209*S)));credit=' '.join(r['credit'].split());txt(d,(640,612),credit[:108],SMALL,MUT,'mt')
 elif mode=='photo1':lathe_view(d,t,'lathe')
 elif mode=='photo2':curls(d,t,'long')
 else:forms(d,t,'materials')

def extra_scene(im,d,i,t):
 sc=extra[i-8];m=sc['mode'];title=sc['title'];sub=sc['subtitle'];h=HEAD
 while h.getlength(title)>1155*S:h=font('Georgia Bold.ttf',int(h.size/S)-2)
 txt(d,(60,88),title,h);txt(d,(60,157),sub,SUB)
 if m in CUTAWAYS and 4.8<t<8.5:
  show_photo(d,im,t-4.8,CUTAWAYS[m]);return
 if m in ('zoom','strain','plane','rake','friction','heat','flow','groove','short','bue','coolant','diagnose','recap'):section_cut(d,t,m)
 elif m in ('lathe','feed','depth'):lathe_view(d,t,m)
 elif m=='thickness':thickness(d,t)
 elif m=='loop':
  d.rounded_rectangle((80,330,450,460),radius=8,fill=METAL,outline=INK,width=4);d.line((105,349,420,349),fill=(222,232,229),width=10);smalltag(d,265,515,'SOLID STEEL');arrow(d,(470,395),(590,395),TEAL,6);grow(d,spiral(885,365,45,177,1.8),t%7,25,3.5);smalltag(d,890,583,'CONTROLLED CHIP')
 elif m in ('curves','long','nest','fracture'):curls(d,t,m)
 elif m=='insert':insert(d,t)
 elif m in ('angles','finish'):paired_cut(d,t,m)
 elif m=='window':window(d,t)
 elif m in ('materials','segmented'):forms(d,t,m)
 elif m in ('bore','parting'):bore(d,t,m)
 elif m in ('mill','millchip'):milling(d,t,m)
 elif m in ('drill','flutes'):drilling(d,t,m)
 elif m.startswith('photo'):photo(d,im,t,m)
 else:raise ValueError(m)
