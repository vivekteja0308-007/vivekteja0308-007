"""Compose the exploded 3D matrix and animate the conceptual bus activity."""
import argparse,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
p=argparse.ArgumentParser();p.add_argument('--render',required=True);p.add_argument('--data',required=True);p.add_argument('--gif',required=True);p.add_argument('--png',required=True);a=p.parse_args()
r=Path(a.render);data=json.loads(Path(a.data).read_text());anchors=json.loads((r/'projection.json').read_text())
assert len(data)==len(anchors)==6
W,H=1080,980;total=sum(len(x['tech']) for x in data)
colors=[(180,145,255),(80,205,255),(80,235,175),(255,192,98),(105,151,255),(255,139,170)]
base=Image.new('RGB',(W,H),(5,10,21));fog=Image.new('RGB',(W,H));d=ImageDraw.Draw(fog)
d.ellipse((0,80,650,920),fill=(17,29,60));d.ellipse((250,280,800,770),fill=(8,23,43));base=ImageChops.screen(base,fog.filter(ImageFilter.GaussianBlur(135)))
raw=Image.open(r/'matrix.png').convert('RGBA')
# Show the entire sculpture, then use pixel-perfect projected endpoints for labels.
scale=.93;ox=-35;oy=108
raw=raw.resize((round(raw.width*scale),round(raw.height*scale)),Image.Resampling.LANCZOS)
layer=Image.new('RGBA',(W,H));layer.alpha_composite(raw,(ox,oy))
bright=Image.new('RGB',(W,H));bright.paste(layer.convert('RGB'),mask=layer.getchannel('A'))
mask=bright.convert('L').point(lambda v:max(0,min(255,(v-105)*2)))
halo=Image.new('RGB',(W,H));halo.paste(bright,mask=mask)
base=ImageChops.screen(base,halo.filter(ImageFilter.GaussianBlur(12))).convert('RGBA');base.alpha_composite(layer)
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def txt(d,x,y,s,n,c,b=False,anchor=None):d.text((x,y),s,font=font(n,b),fill=c,anchor=anchor)
d=ImageDraw.Draw(base);d.rounded_rectangle((1,1,W-2,H-2),radius=22,outline=(34,53,77),width=1)
txt(d,31,23,'TECHNICAL INTELLIGENCE MATRIX',27,(240,245,255),True)
txt(d,32,60,'VIVEK TEJA RAVULA  /  PROFILE TECHNOLOGY STACK',11,(139,166,199),True)
txt(d,1049,24,str(total)+' TECHNOLOGIES',18,(121,226,255),True,'ra')
txt(d,1049,53,'6 engineering domains',11,(133,163,194),False,'ra')
d.line((31,88,1049,88),fill=(34,53,77),width=1)
positions=[]
for i,(g,pt,c) in enumerate(zip(data,anchors,colors)):
 x=pt[0]*scale+ox;y=pt[1]*scale+oy;positions.append((x,y))
 # Every chip count remains grounded in the profile-listed technologies.
 labelx=635;labely=y-37
 d.line([(x+16,y),(588,y),(624,y)],fill=(*c,185),width=1)
 d.ellipse((x+11,y-5,x+21,y+5),fill=(8,16,30),outline=c,width=2)
 txt(d,labelx,labely,g['category'],22,(230,240,251),True)
 txt(d,labelx,labely+30,'  ·  '.join(g['tech']),13,c,True)
 txt(d,labelx,labely+52,g['purpose'],12,(142,169,199))
 # Small chip counter: count of tools, not expertise.
 txt(d,1045,labely+3,str(len(g['tech']))+' CHIPS',10,c,True,'ra')
d.line((31,937,1049,937),fill=(34,53,77),width=1)
txt(d,31,950,'One chip per profile-listed technology. Layers represent functional domains, not proficiency or a mandatory architecture.',11,(127,155,183))
def render(f,n=48):
 layer=Image.new('RGBA',(W,H));g=ImageDraw.Draw(layer);phase=f/n*6
 for i,((x,y),c) in enumerate(zip(positions,colors)):
  q=(phase-i)%6
  if q>1.35:continue
  t=min(1,q/1.05);alpha=min(1,q/.15,(1.35-q)/.3)
  end=624;px=x+16+(end-x-16)*t
  for k in range(16):
   qx=px-k*3
   if qx<x+16:break
   g.ellipse((qx-3,y-3,qx+3,y+3),fill=(*c,round(185*(1-k/16)*alpha)))
  g.ellipse((px-5,y-5,px+5,y+5),fill=(*c,round(230*alpha)))
  g.ellipse((px-2,y-2,px+2,y+2),fill=(246,255,255,round(255*alpha)))
 im=Image.alpha_composite(base,layer.filter(ImageFilter.GaussianBlur(8)));im=Image.alpha_composite(im,layer);return im.convert('RGB')
first=render(13);first.save(a.png,optimize=True)
pal=first.quantize(colors=248,method=Image.Quantize.MEDIANCUT)
frames=[render(i).resize((960,871),Image.Resampling.LANCZOS).quantize(palette=pal,dither=Image.Dither.NONE) for i in range(48)]
frames[0].save(a.gif,save_all=True,append_images=frames[1:],duration=120,loop=0,optimize=True,disposal=1)
with Image.open(a.gif) as im:
 assert im.n_frames==48
 print(im.n_frames,im.size,Path(a.gif).stat().st_size)
