"""Compose the 3D portal and looping light signals; real contact links live in README."""
import argparse,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
p=argparse.ArgumentParser();p.add_argument('--render',required=True);p.add_argument('--gif',required=True);p.add_argument('--png',required=True);a=p.parse_args()
r=Path(a.render);data=json.loads((r/'projection.json').read_text());W,H=1130,730;oy=24
base=Image.new('RGB',(W,H),(5,10,23));fog=Image.new('RGB',(W,H));d=ImageDraw.Draw(fog)
d.ellipse((210,50,910,590),fill=(15,32,64));d.ellipse((0,260,420,640),fill=(5,30,45));d.ellipse((770,260,1200,620),fill=(26,17,43));base=ImageChops.screen(base,fog.filter(ImageFilter.GaussianBlur(110)))
raw=Image.open(r/'gateway.png').convert('RGBA');layer=Image.new('RGBA',(W,H));layer.alpha_composite(raw,(0,oy));light=Image.new('RGB',(W,H));light.paste(layer.convert('RGB'),mask=layer.getchannel('A'))
mask=light.convert('L').point(lambda v:max(0,min(255,(v-115)*2)));halo=Image.new('RGB',(W,H));halo.paste(light,mask=mask)
base=ImageChops.screen(base,halo.filter(ImageFilter.GaussianBlur(15))).convert('RGBA');base.alpha_composite(layer)
def font(s,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',s)
def txt(d,x,y,t,s,c,b=False,anchor=None):d.text((x,y),t,font=font(s,b),fill=c,anchor=anchor)
d=ImageDraw.Draw(base);d.rounded_rectangle((1,1,W-2,H-2),radius=22,outline=(35,54,78),width=1)
txt(d,32,23,'COLLABORATION GATEWAY',28,(239,246,255),True)
txt(d,33,60,'VIVEK TEJA RAVULA  /  LET’S BUILD INTELLIGENT SOFTWARE TOGETHER',11,(135,166,195),True)
txt(d,1097,28,'OPEN TO COLLABORATE',14,(128,223,248),True,'ra')
d.line((32,88,1097,88),fill=(33,52,76),width=1)
colors=[(99,219,255),(120,166,255),(196,145,255),(255,192,109)]
labels=[('GitHub','Open-source & code'),('LinkedIn','Professional connections'),('Portfolio','Explore selected work'),('Email','Direct conversation')]
for (x,y),(t,sub),c in zip(data['labels'],labels,colors):
 txt(d,x,632,t,22,(239,245,253),True,'ma');txt(d,x,662,sub,13,c,False,'ma')
txt(d,W/2,706,'Use the contact links below this animation to open each destination.',11,(128,157,187),False,'ma')
def render(f,n=40):
 l=Image.new('RGBA',(W,H));g=ImageDraw.Draw(l)
 for i,(route,c) in enumerate(zip(data['routes'],colors)):
  q=(f/n*2-i*.20)%1
  j=min(100,round(q*100));alpha=min(1,q/.13,(1-q)/.13)
  for k in range(13):
   idx=j-k
   if idx<0:break
   x,y=route[idx];y+=oy;g.ellipse((x-3,y-3,x+3,y+3),fill=(*c,round(190*(1-k/13)*alpha)))
  x,y=route[j];y+=oy;g.ellipse((x-5,y-5,x+5,y+5),fill=(*c,round(240*alpha)))
  g.ellipse((x-2,y-2,x+2,y+2),fill=(250,255,255,round(255*alpha)))
 im=Image.alpha_composite(base,l.filter(ImageFilter.GaussianBlur(8)));im=Image.alpha_composite(im,l);return im.convert('RGB')
first=render(8);first.save(a.png,optimize=True);pal=first.quantize(colors=248,method=Image.Quantize.MEDIANCUT)
imgs=[render(i).resize((1060,685),Image.Resampling.LANCZOS).quantize(palette=pal,dither=Image.Dither.NONE) for i in range(40)]
imgs[0].save(a.gif,save_all=True,append_images=imgs[1:],duration=110,loop=0,optimize=True,disposal=1)
with Image.open(a.gif) as im:
 assert im.n_frames==40
 print(im.size,im.n_frames,Path(a.gif).stat().st_size)
