"""Cinematic project exhibits. Motion illustrates the stated design intent."""
import argparse,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
p=argparse.ArgumentParser();p.add_argument('--art',required=True);p.add_argument('--data',required=True);p.add_argument('--gif',required=True);p.add_argument('--preview',required=True);a=p.parse_args()
projects=json.loads(Path(a.data).read_text())
W,H=1100,620;colors=[(183,141,255),(255,121,174),(94,209,255),(255,163,89),(85,238,181)]
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def txt(d,xy,s,n,c,b=False,anchor=None):d.text(xy,s,font=font(n,b),fill=c,anchor=anchor)
def scene(i):
 m=projects[i];c=colors[i];base=Image.new('RGB',(W,H),(7,12,23));light=Image.new('RGB',(W,H));g=ImageDraw.Draw(light);g.ellipse((45,95,580,565),fill=tuple(int(x*.17) for x in c));base=ImageChops.screen(base,light.filter(ImageFilter.GaussianBlur(90)))
 base=base.convert('RGBA');art=Image.open(Path(a.art)/f'lab_{i}.png').convert('RGBA');art=art.crop(art.getbbox());art.thumbnail((574,432),Image.Resampling.LANCZOS)
 # Center on the left engineering stage, without excessive empty area.
 base.alpha_composite(art,(310-art.width//2,340-art.height//2))
 d=ImageDraw.Draw(base);d.rounded_rectangle((1,1,W-2,H-2),radius=19,outline=(38,55,78),width=1)
 txt(d,(30,23),'ENGINEERING INTELLIGENCE LAB',24,(238,246,255),True)
 txt(d,(31,57),'VIVEK TEJA RAVULA  /  SELECTED PROJECT EXHIBITS',11,(130,159,190),True)
 txt(d,(1070,25),f'EXHIBIT {i+1} / {len(projects)}',12,c,True,'ra')
 d.line((30,87,1070,87),fill=(34,52,72),width=1)
 d.line((613,116,613,545),fill=(31,50,70),width=1)
 # Project explanation: exact name, evidence and an illustrative flow.
 txt(d,(637,113),m['category'].upper(),11,c,True)
 title_size=28 if len(m['name'])>21 else 34
 txt(d,(635,137),m['name'],title_size,(237,245,255),True)
 txt(d,(637,185),m['evidence'],11,(157,181,208),True)
 for k,s in enumerate(m['description']):txt(d,(637,220+k*20),s,14,(193,210,229))
 d.line((637,273,1069,273),fill=(31,50,70),width=1)
 txt(d,(637,289),'CONCEPTUAL ENGINEERING FLOW',11,c,True)
 for j,(stage,detail) in enumerate(m['flow']):
  y=323+j*73
  if j<2:d.line((649,y+15,649,y+73),fill=(44,67,91),width=2)
  d.ellipse((643,y-6,655,y+6),fill=(13,25,42),outline=c,width=2)
  txt(d,(672,y-11),stage,17,(232,240,251),True)
  txt(d,(672,y+15),detail,12,(151,177,204))
 txt(d,(30,562),'3D CONCEPT MODEL',11,c,True)
 txt(d,(30,581),'Illustrative model and flow; not a live system demo.',11,(127,155,183))
 for j,mj in enumerate(projects):
  x=637+86*j
  d.rounded_rectangle((x,575,x+77,581),radius=3,fill=c if j==i else (38,54,73))
 return base
scenes=[scene(i) for i in range(len(projects))]
def frame(i,f):
 b=scenes[i].copy();l=Image.new('RGBA',b.size);d=ImageDraw.Draw(l);t=f/19;yy=323+146*t
 d.ellipse((643,yy-6,655,yy+6),fill=(*colors[i],220));d.ellipse((647,yy-2,651,yy+2),fill=(248,255,255,255))
 b=Image.alpha_composite(b,l.filter(ImageFilter.GaussianBlur(7)));b=Image.alpha_composite(b,l)
 return b.convert('RGB')
# Five readable static views plus 100 lightweight frames. Shared palette sampled
# across each scene, with the animation switching projects every five seconds.
preview=Image.new('RGB',(1100,310*3),(7,12,23))
for i,b in enumerate(scenes):preview.paste(b.convert('RGB').resize((550,310),Image.Resampling.LANCZOS),((i%2)*550,(i//2)*310))
d=ImageDraw.Draw(preview);txt(d,(573,682),'FIVE ENGINEERING EXHIBITS',22,(234,242,255),True)
txt(d,(574,722),'Every flow illustrates the project concept.',14,(146,176,204))
txt(d,(574,747),'Public evidence status is shown on each scene.',14,(146,176,204))
preview.save(a.preview,optimize=True)
sample=Image.new('RGB',(550,310*5))
for i,b in enumerate(scenes):sample.paste(b.convert('RGB').resize((550,310)),(0,i*310))
pal=sample.quantize(colors=250,method=Image.Quantize.MEDIANCUT)
frames=[frame(i,f).resize((1000,564),Image.Resampling.LANCZOS).quantize(palette=pal,dither=Image.Dither.NONE) for i in range(len(projects)) for f in range(20)]
frames[0].save(a.gif,save_all=True,append_images=frames[1:],duration=250,loop=0,optimize=True,disposal=1)
with Image.open(a.gif) as im:
 assert im.n_frames==100 and im.info['loop']==0
 print('Validated',im.n_frames,im.size,Path(a.gif).stat().st_size)
