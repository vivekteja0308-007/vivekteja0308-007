"""Compose a profile hero from genuine Blender camera-orbit frames."""
import argparse
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
p=argparse.ArgumentParser();p.add_argument('--frames',required=True);p.add_argument('--gif');p.add_argument('--png',required=True);a=p.parse_args()
frames=sorted(Path(a.frames).glob('frame_*.png'));assert frames
W,H=1160,486
base=Image.new('RGB',(W,H),(5,10,23))
fog=Image.new('RGB',(W,H));d=ImageDraw.Draw(fog);d.ellipse((550,-80,1260,570),fill=(20,37,75));d.ellipse((640,40,1100,440),fill=(11,32,61));base=ImageChops.screen(base,fog.filter(ImageFilter.GaussianBlur(100)))
d=ImageDraw.Draw(base);d.rounded_rectangle((1,1,W-2,H-2),radius=22,outline=(34,55,84),width=1)
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def txt(d,x,y,s,n,c,b=False,anchor=None):d.text((x,y),s,font=font(n,b),fill=c,anchor=anchor)
txt(d,40,33,'AI-FOCUSED ENGINEERING',13,(115,214,250),True)
txt(d,37,68,'VIVEK TEJA',54,(239,246,255),True)
txt(d,37,129,'RAVULA',54,(148,210,255),True)
txt(d,40,203,'CSE student  •  Full-stack developer',19,(218,230,247),True)
txt(d,41,231,'Vardhaman College of Engineering · Hyderabad',13,(138,173,205))
d.line((41,268,556,268),fill=(42,68,96),width=1)
txt(d,41,287,'Building intelligent software for',21,(230,241,255),True)
txt(d,41,314,'real-world challenges.',21,(230,241,255),True)
for x,y,t,c in [(42,365,'AI & LLMs',(132,206,255)),(222,365,'Multi-agent systems',(182,150,255)),(42,399,'Full-stack & cloud',(128,229,215)),(259,399,'Algorithms',(255,203,119))]:
 d.ellipse((x,y+7,x+6,y+13),fill=c);txt(d,x+15,y,t,14,c,True)
txt(d,42,453,'LEARN · BUILD · ITERATE',10,(116,147,179),True)
def render(path):
 im=Image.open(path).convert('RGBA')
 # Smooth sampling noise while retaining high-contrast illuminated curves.
 rgb=im.convert('RGB');rgb=Image.blend(rgb,rgb.filter(ImageFilter.MedianFilter(3)),.28);rgb.putalpha(im.getchannel('A'));im=rgb.resize((552,478),Image.Resampling.LANCZOS)
 clear=Image.new('RGBA',(W,H));clear.alpha_composite(im,(600,2))
 light=Image.new('RGB',(W,H));light.paste(clear.convert('RGB'),mask=clear.getchannel('A'))
 mask=light.convert('L').point(lambda v:max(0,min(255,round((v-130)*1.65))))
 bloom=Image.new('RGB',(W,H));bloom.paste(light,mask=mask)
 bg=ImageChops.screen(base,bloom.filter(ImageFilter.GaussianBlur(10))).convert('RGBA');bg.alpha_composite(clear)
 return bg.convert('RGB')
first=render(frames[0]);first.save(a.png,optimize=True)
if a.gif:
 assert len(frames)==24
 # Shared palette minimizes color flicker; camera motion is rendered, not translated.
 sample=Image.new('RGB',(580,243*4))
 for k,i in enumerate([0,6,12,18]):sample.paste(render(frames[i]).resize((580,243)),(0,k*243))
 pal=sample.quantize(colors=248,method=Image.Quantize.MEDIANCUT)
 imgs=[render(f).resize((1120,469),Image.Resampling.LANCZOS).quantize(palette=pal,dither=Image.Dither.NONE) for f in frames]
 imgs[0].save(a.gif,save_all=True,append_images=imgs[1:],duration=110,loop=0,optimize=True,disposal=1)
 with Image.open(a.gif) as g:assert g.n_frames==24;print(g.size,g.n_frames,Path(a.gif).stat().st_size)
