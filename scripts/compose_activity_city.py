"""Create a readable static preview and lightweight looping GIF from real 3D frames."""
import argparse, json, datetime as dt, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def font(size,bold=False):
    name='DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    for p in [Path('/usr/share/fonts/truetype/dejavu')/name,Path(name)]:
        try:return ImageFont.truetype(str(p),size)
        except OSError:pass
    return ImageFont.load_default()
def compose(raw,data,width):
    # Design system: proportions are stable at all output sizes.
    s=width/1000;scale=lambda x:round(x*s)
    days=sorted(data['days'],key=lambda a:a['date'])
    total=sum(d['count'] for d in days);active=sum(d['count']>0 for d in days);peak=max((d['count'] for d in days),default=0)
    H=scale(735);bg=(10,15,23);c=Image.new('RGB',(width,H),bg)
    # Noise reduction on the reflective water surface, retaining architectural edges.
    raw=raw.convert('RGB')
    clean=raw.filter(ImageFilter.MedianFilter(3))
    raw=Image.blend(raw,clean,.42)
    w,h=raw.size
    water=raw.filter(ImageFilter.GaussianBlur(2.1))
    blend=Image.new("L",raw.size,0); bd=ImageDraw.Draw(blend)
    for y in range(round(h*.72),h):
        bd.line((0,y,w,y),fill=min(230,round(230*(y/h-.72)/.12)))
    raw=Image.composite(water,raw,blend)
    raw=raw.crop((0,round(h*.065),w,round(h*.96))).resize((width,scale(573)),Image.Resampling.LANCZOS)
    # Fade into the surrounding panel at top and bottom; not a second card.
    mask=Image.new('L',raw.size,255);md=ImageDraw.Draw(mask)
    for y in range(scale(34)):
        a=round(255*y/max(1,scale(34)-1))
        md.line((0,y,width,y),fill=a);md.line((0,raw.height-y-1,width,raw.height-y-1),fill=a)
    c.paste(raw,(0,scale(69)),mask)
    d=ImageDraw.Draw(c); pale=(236,243,253); muted=(143,164,189); teal=(108,231,248); gold=(255,194,117)
    def txt(x,y,t,size=15,color=pale,b=False,anchor=None):
        d.text((scale(x),scale(y)),str(t),font=font(max(9,scale(size)),b),fill=color,anchor=anchor)
    def line(x,y,x2,y2,color):
        d.line((scale(x),scale(y),scale(x2),scale(y2)),fill=color,width=max(1,scale(1)))
    txt(32,25,'ENGINEERING ACTIVITY CITY',25,pale,True)
    txt(33,60,'VIVEK TEJA RAVULA  /  GITHUB CONTRIBUTION HISTORY',11,muted,True)
    for x,n,label in [(630,total,'CONTRIBUTIONS'),(765,active,'ACTIVE DAYS'),(892,peak,'PEAK DAY')]:
        txt(x,23,n,29,teal if x!=892 else gold,True)
        txt(x,61,label,10,muted,True)
    line(32,94,968,94,(31,48,63))
    # Calendar: each cell is a real date. Date order is left-to-right by week.
    line(32,620,968,620,(36,54,70))
    txt(32,632,'CONTRIBUTION CALENDAR',12,pale,True)
    if days:
        txt(32,650,f"{days[0]['date']}  —  {days[-1]['date']}",10,muted)
        start=dt.date.fromisoformat(days[0]['date'])
        colors=[(31,43,55),(36,163,191),(76,117,234),(165,103,235),(245,166,84)]
        for a in days:
            offset=(dt.date.fromisoformat(a['date'])-start).days
            col,row=divmod(offset,7);q=a['count'];k=0 if q==0 else 1 if q<=2 else 2 if q<=6 else 3 if q<=14 else 4
            x=32+col*10;y=667+row*8
            d.rounded_rectangle((scale(x),scale(y),scale(x+7),scale(y+5)),radius=max(1,scale(1)),fill=colors[k])
    txt(625,632,'HOW TO READ THE CITY',12,pale,True)
    txt(625,652,'Each tower = one active day',11,muted)
    txt(625,669,'Height increases with contribution count',11,muted)
    for i,(label,color) in enumerate([('1–2',(36,163,191)),('3–6',(76,117,234)),('7–14',(165,103,235)),('15+',(245,166,84))]):
        x=625+i*85
        d.rounded_rectangle((scale(x),scale(695),scale(x+11),scale(706)),radius=max(1,scale(2)),fill=color)
        txt(x+17,693,label,11,muted)
    d.rounded_rectangle((scale(1),scale(1),width-2,H-2),radius=scale(19),outline=(36,55,72),width=max(1,scale(1)))
    return c

def main():
    p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--frames',required=True);p.add_argument('--gif');p.add_argument('--png');p.add_argument('--width',type=int,default=1000);a=p.parse_args()
    data=json.loads(Path(a.data).read_text(encoding='utf-8'));frames=sorted(Path(a.frames).glob('frame_*.png'))
    if not frames:raise SystemExit('No render frames.')
    first=compose(Image.open(frames[0]),data,a.width)
    if a.png:first.save(a.png,optimize=True)
    if a.gif:
        # Shared palette reduces colour shifts across adjacent frames.
        if len(frames)<2:raise SystemExit('Animation requires multiple frames.')
        thumb=Image.new('RGB',(500,round(500*735/1000)*min(4,len(frames))))
        for i,f in enumerate(frames[::max(1,len(frames)//4)][:4]):
            thumb.paste(compose(Image.open(f),data,500),(0,i*round(500*735/1000)))
        pal=thumb.quantize(colors=240,method=Image.Quantize.MEDIANCUT)
        imgs=[compose(Image.open(f),data,a.width).quantize(palette=pal,dither=Image.Dither.NONE) for f in frames]
        imgs[0].save(a.gif,save_all=True,append_images=imgs[1:],duration=100,loop=0,optimize=True,disposal=1)
        with Image.open(a.gif) as im:
            assert im.n_frames>=2 and im.info['loop']==0
            print(f'{im.n_frames} frames; {im.size}; {Path(a.gif).stat().st_size:,} bytes')
if __name__=='__main__':main()
