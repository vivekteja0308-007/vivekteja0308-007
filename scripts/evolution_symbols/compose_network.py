"""Compose a dark-space 3D milestone network with smooth travelling fiber pulses."""
import argparse,json,math,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
p=argparse.ArgumentParser();p.add_argument('--render',required=True);p.add_argument('--data',required=True);p.add_argument('--gif',required=True);p.add_argument('--png',required=True);a=p.parse_args()
r=Path(a.render);meta=json.loads((r/'projection.json').read_text());ms=json.loads(Path(a.data).read_text());assert len(ms)==len(meta['paths'])==6
W,H=1120,1060;shift=25
rng=random.Random(1947)
base=Image.new('RGB',(W,H),(4,10,22))
# Low-frequency blue/teal cloud illumination on a starfield, with no stock imagery.
fog=Image.new('RGB',(W,H));fd=ImageDraw.Draw(fog)
for x,y,w,h,c in [(350,270,470,230,(10,27,51)),(650,670,500,280,(7,20,47)),(900,300,330,400,(5,32,45)),(180,720,380,240,(9,24,47)),(540,470,240,440,(12,34,61))]:
 fd.ellipse((x-w/2,y-h/2,x+w/2,y+h/2),fill=c)
base=ImageChops.screen(base,fog.filter(ImageFilter.GaussianBlur(105)));d=ImageDraw.Draw(base)
for i in range(155):
 x,y=rng.randrange(17,W-17),rng.randrange(105,H-20);b=rng.randrange(23,85)
 d.ellipse((x,y,x+(1 if i%8==0 else 0),y+(1 if i%8==0 else 0)),fill=(b//2,b*3//4,b))
raw=Image.open(r/'network.png').convert('RGBA')
# Soft real emission halos across the sculpture. Preserve sharp geometry.
clear=Image.new('RGBA',(W,H));clear.alpha_composite(raw,(0,shift))
bright=Image.new('RGB',(W,H));bright.paste(clear.convert('RGB'),mask=clear.getchannel('A'))
l=bright.convert('L').point(lambda v:max(0,min(255,int((v-105)*1.7))))
halo=Image.new('RGB',(W,H));halo.paste(bright,mask=l)
base=ImageChops.screen(base,halo.filter(ImageFilter.GaussianBlur(18)))
base=ImageChops.screen(base,halo.filter(ImageFilter.GaussianBlur(4)))
base=base.convert('RGBA');base.alpha_composite(clear)
def font(size,b=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',size)
def tx(d,x,y,s,size,color,b=False,anchor=None):d.text((x,y),s,font=font(size,b),fill=color,anchor=anchor)
d=ImageDraw.Draw(base);d.rounded_rectangle((1,1,W-2,H-2),radius=20,outline=(30,50,73),width=1)
tx(d,36,25,'EVOLUTION TIMELINE',31,(234,245,255),True)
tx(d,37,66,'VIVEK TEJA RAVULA  /  ENGINEERING MILESTONE NETWORK',11,(124,160,193),True)
tx(d,1086,28,'JUN 2026 — JAN 2027',15,(172,220,247),True,'ra')
tx(d,1086,54,'Verified public GitHub commits · UTC',10,(112,146,182),False,'ra')
d.line((35,91,1085,91),fill=(26,48,72),width=1)
# Direct labels near the respective districts, away from the bright geometry.
# Label placement determined by projection, then offset toward clear outer space.
palette=[(114,164,255),(87,241,204),(100,206,255),(255,159,102),(183,144,255),(255,207,104)]
for i,(m,(x,y)) in enumerate(zip(ms,meta['centers'])):
 y+=shift
 # Upper districts: above, other districts below. Keep texts within canvas.
 ly=y-178 if i in (0,1) else y+(65 if i==5 else 84)
 x=max(138,min(982,x))
 if i in (0,1):ly=max(107,ly)
 else:ly=min(H-69,ly)
 tx(d,x,ly,m['date'],12,palette[i],True,'ma')
 tx(d,x,ly+18,m['title'],19,(235,246,255),True,'ma')
 tx(d,x,ly+43,m['event'],11,(145,180,211),False,'ma')
# Core identifier is integrated immediately under the nucleus.
hx,hy=meta['hub'];hy+=shift
tx(d,hx-48,hy+103,'VIVEK TEJA',14,(182,225,255),True,'ma')
tx(d,hx-48,hy+124,'ENGINEERING CORE',10,(112,166,201),True,'ma')
tx(d,36,H-29,'Six selected milestones  •  Clockwise chronological order  •  Light traces represent the connections',11,(110,148,180))
# One complete pulse moves along each branch in chronological sequence. The pulse
# follows the actual projected 3D spline, not a generic straight line.
def render(f,n=48):
 layer=Image.new('RGBA',(W,H));g=ImageDraw.Draw(layer)
 phase=(f/n)*6
 for i,path in enumerate(meta['paths']):
  q=(phase-i)%6
  if q>1.38:continue
  alpha=min(1,q/.12,(1.38-q)/.28)
  t=min(1,q/1.08);j=round(t*100)
  for k in range(16,0,-1):
   lidx=j-k
   if lidx<0:continue
   x,y=path[lidx];y+=shift;A=round(170*(1-k/17)*alpha)
   g.ellipse((x-3,y-3,x+3,y+3),fill=(*palette[i],A))
  x,y=path[j];y+=shift;g.ellipse((x-5,y-5,x+5,y+5),fill=(207,250,255,round(alpha*250)))
  g.ellipse((x-2,y-2,x+2,y+2),fill=(247,255,255,round(alpha*255)))
 im=Image.alpha_composite(base,layer.filter(ImageFilter.GaussianBlur(9)));im=Image.alpha_composite(im,layer)
 return im.convert('RGB')
first=render(9);first.save(a.png,optimize=True)
# One shared color palette helps preserve stable glass tones in motion.
pal=first.quantize(colors=248,method=Image.Quantize.MEDIANCUT)
frames=[render(i).resize((960,909),Image.Resampling.LANCZOS).quantize(palette=pal,dither=Image.Dither.NONE) for i in range(48)]
frames[0].save(a.gif,save_all=True,append_images=frames[1:],duration=120,loop=0,optimize=True,disposal=1)
with Image.open(a.gif) as x:
 assert x.n_frames>=45 and x.info['loop']==0
 print(x.n_frames,x.size,Path(a.gif).stat().st_size)
