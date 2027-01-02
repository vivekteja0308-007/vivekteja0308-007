"""Compose the six 3D milestones into a looping, data-grounded timeline."""
import json, math, argparse
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
p=argparse.ArgumentParser();p.add_argument('--art',required=True);p.add_argument('--data',required=True);p.add_argument('--gif',required=True);p.add_argument('--png',required=True);a=p.parse_args()
data=json.loads(Path(a.data).read_text());assert len(data)==6 and all(x['url'].startswith('https://github.com/vivekteja0308-007/') for x in data)
W,H=1080,780
colors=[(131,152,255),(71,237,191),(79,205,255),(255,139,90),(218,132,255),(255,201,100)]
def font(size,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',size)
def txt(d,xy,t,size,fill,b=False,anchor=None):d.text(xy,t,font=font(size,b),fill=fill,anchor=anchor)
base=Image.new('RGBA',(W,H),(8,12,22,255));d=ImageDraw.Draw(base)
# Quiet, glass-inspired dark field with lighting bloom behind each object.
nodes=[(192,122),(540,122),(888,122),(888,446),(540,446),(192,446)]
for (x,y),col in zip(nodes,colors):
 glow=Image.new('RGBA',(W,H));g=ImageDraw.Draw(glow);g.ellipse((x-103,y+20,x+103,y+185),fill=(*col,35));base=Image.alpha_composite(base,glow.filter(ImageFilter.GaussianBlur(60)))
d=ImageDraw.Draw(base);d.rounded_rectangle((1,1,W-2,H-2),radius=22,outline=(44,57,79),width=1)
txt(d,(29,25),'EVOLUTION TIMELINE',29,(239,244,254),True)
txt(d,(30,62),'VIVEK TEJA RAVULA  /  SELECTED PUBLIC ENGINEERING MILESTONES',11,(139,161,190),True)
txt(d,(1050,28),'JUN 2026 — JAN 2027',14,(193,209,227),True,'ra')
txt(d,(1050,52),'GitHub commit dates · UTC',11,(123,145,173),False,'ra')
# Route: precise chronology, not evenly proportional calendar time.
route=[(62,122),(192,122),(540,122),(888,122),(1023,122),(1023,446),(888,446),(540,446),(192,446),(62,446)]
d.line(route,fill=(36,59,82),width=3,joint='curve')
for i,((x,y),col,m) in enumerate(zip(nodes,colors,data)):
 d.ellipse((x-7,y-7,x+7,y+7),fill=(13,22,35),outline=col,width=2)
 d.ellipse((x-2,y-2,x+2,y+2),fill=col)
 # dates and details are separate from imagery; no tiny text on sculptures
 yy=y+227
 txt(d,(x,yy),m['date'],11,col,True,'ma')
 txt(d,(x,yy+21),m['title'],22,(241,247,255),True,'ma')
 txt(d,(x,yy+50),m['event'],13,(183,200,222),False,'ma')
 txt(d,(x,yy+70),m['domain'],11,(120,149,179),False,'ma')
# subtle arrow along route
for x,y,sign in [(365,122,1),(715,122,1),(1023,280,0),(715,446,-1),(365,446,-1)]:
 if sign:d.polygon([(x+sign*6,y),(x-sign*4,y-4),(x-sign*4,y+4)],fill=(86,119,144))
 else:d.polygon([(x,y+6),(x-4,y-4),(x+4,y-4)],fill=(86,119,144))
# Make space for a compact footer, no duplicate headline or filler.
# Final row has a clear bottom margin.
arts=[]
for i in range(6):
 im=Image.open(Path(a.art)/f'artifact_{i}.png').convert('RGBA');bbox=im.getbbox();im=im.crop(bbox);im.thumbnail((286,204),Image.Resampling.LANCZOS);arts.append(im)
lengths=[math.dist(u,v) for u,v in zip(route,route[1:])];total=sum(lengths)
def coord(dist):
 for j,L in enumerate(lengths):
  if dist<=L:
   u,v=route[j],route[j+1];q=dist/L;return (u[0]+q*(v[0]-u[0]),u[1]+q*(v[1]-u[1]))
  dist-=L
 return route[-1]
def render(f,n=40):
 img=base.copy()
 for i,((x,y),im) in enumerate(zip(nodes,arts)):
  # small floating drift, not an artificial perspective rotation
  offset=round(3*math.sin(2*math.pi*f/n+i*.65))
  img.alpha_composite(im,(x-im.width//2,y+16+(204-im.height)//2+offset))
 # Traveling light traces the verified chronological path.
 layer=Image.new('RGBA',img.size);g=ImageDraw.Draw(layer)
 q=f/n;fade=min(1,q*10,(1-q)*10)
 for j in range(1,25):
  dist=total*q-j*4
  if dist<0:continue
  x,y=coord(dist);alpha=round((24-j)/24*fade*210);g.ellipse((x-3,y-3,x+3,y+3),fill=(104,214,255,alpha))
 x,y=coord(total*q);r=6;g.ellipse((x-r,y-r,x+r,y+r),fill=(210,250,255,round(255*fade)))
 img=Image.alpha_composite(img,layer.filter(ImageFilter.GaussianBlur(5)));img=Image.alpha_composite(img,layer)
 return img.convert('RGB')
first=render(9);first.save(a.png,optimize=True)
# Shared palette; 40 frames, 4 seconds, seamless pulse reset.
pal=first.quantize(colors=208,method=Image.Quantize.MEDIANCUT)
frames=[render(i).quantize(palette=pal,dither=Image.Dither.NONE) for i in range(40)]
frames[0].save(a.gif,save_all=True,append_images=frames[1:],duration=100,loop=0,optimize=True,disposal=1)
with Image.open(a.gif) as im:
 assert im.n_frames==40 and im.info['loop']==0
 print(im.n_frames,im.size,Path(a.gif).stat().st_size)
