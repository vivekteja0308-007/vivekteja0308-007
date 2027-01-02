#!/usr/bin/env python3
"""Render an original isometric contribution city using public GitHub daily counts."""
import argparse, datetime as dt, html, json, math, os, re, urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets'
DEFAULT_DATA=ASSETS/'engineering-activity-city.json'
DEFAULT_SVG=ASSETS/'engineering-activity-city.svg'

def validate(raw):
    if not re.fullmatch(r'[A-Za-z0-9-]{1,39}',raw.get('user','')):raise ValueError('Invalid GitHub username')
    days=sorted(raw['days'],key=lambda x:x['date'])
    if not 300<=len(days)<=380:raise ValueError('Incomplete contribution calendar')
    for i,x in enumerate(days):
        day=dt.date.fromisoformat(x['date'])
        if type(x['count']) is not int or not 0<=x['count']<=100000:raise ValueError('Invalid daily count')
        if i and day-dt.date.fromisoformat(days[i-1]['date'])!=dt.timedelta(days=1):raise ValueError('Duplicate or missing date')
    return {'user':raw['user'],'source':raw.get('source','GitHub contribution calendar'),'days':days}

class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__();self.cells={};self.labels={};self.active=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'data-date' in a and 'data-level' in a and 'id' in a:self.cells[a['id']]=a['data-date']
        if tag=='tool-tip' and a.get('for'):self.active=a['for'];self.labels[self.active]=''
    def handle_data(self,data):
        if self.active:self.labels[self.active]+=data
    def handle_endtag(self,tag):
        if tag=='tool-tip':self.active=None

def request_json(url,body,token):
    req=urllib.request.Request(url,data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'engineering-activity-city','Accept':'application/vnd.github+json'})
    with urllib.request.urlopen(req,timeout=25) as r:return json.load(r)

def fetch_live(user):
    token=os.environ.get('GITHUB_TOKEN','')
    if token:
        try:
            q='query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'
            res=request_json('https://api.github.com/graphql',{'query':q,'variables':{'login':user}},token)
            if res.get('errors'):raise ValueError('GraphQL returned errors')
            cal=res['data']['user']['contributionsCollection']['contributionCalendar']
            days=[{'date':d['date'],'count':d['contributionCount']} for w in cal['weeks'] for d in w['contributionDays']]
            out=validate({'user':user,'source':'GitHub contribution calendar','days':days})
            if sum(d['count'] for d in days)!=cal['totalContributions']:raise ValueError('Calendar total mismatch')
            return out
        except Exception as e:print('GraphQL unavailable; checking public contribution calendar:',type(e).__name__)
    req=urllib.request.Request('https://github.com/users/'+user+'/contributions',headers={'User-Agent':'engineering-activity-city/1.0','Accept':'text/html'})
    with urllib.request.urlopen(req,timeout=25) as r:body=r.read(4_000_000).decode('utf-8')
    parser=CalendarParser();parser.feed(body);days=[]
    for key,date in parser.cells.items():
        label=parser.labels.get(key,'').strip()
        m=re.match(r'^([\d,]+) contributions? ',label)
        if m:count=int(m.group(1).replace(',',''))
        elif label.startswith('No contributions'):count=0
        else:raise ValueError('Missing or unreadable public day label')
        days.append({'date':date,'count':count})
    return validate({'user':user,'source':'Public GitHub contribution calendar','days':days})

def render(raw):
    data=validate(raw); days=data['days']; active=[x for x in days if x['count']]; total=sum(x['count'] for x in days)
    peak=max(days,key=lambda x:x['count']); maxcount=max(1,peak['count'])
    W,H=1400,820
    n=max(1,len(active));cols=max(1,math.ceil(math.sqrt(n*2.45)));rows=math.ceil(n/cols)
    dx=min(82,1080/(cols+rows+1));dy=min(25,310/(cols+rows+1));ox=700-(cols-rows)*dx/2;oy=310
    X=lambda c,r:(ox+(c-r)*dx,oy+(c+r)*dy)
    p=lambda pts:' '.join(f'{x:.2f},{y:.2f}' for x,y in pts)
    esc=lambda t:html.escape(str(t),quote=True)
    def poly(points,fill,stroke='none',sw=1,opacity=1):
        return f'<polygon points="{p(points)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}" stroke-linejoin="round"/>'
    def line(a,b,stroke,w=1,op=1):
        return f'<path d="M{a[0]:.2f} {a[1]:.2f}L{b[0]:.2f} {b[1]:.2f}" stroke="{stroke}" stroke-width="{w}" opacity="{op}" fill="none" stroke-linecap="round"/>'
    def tx(x,y,t,size=18,fill='#dcecff',weight=400,anchor='start',space=0):
        return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{space}">{esc(t)}</text>'
    colors=['#55eaff','#6689ff','#b47cff','#ffd078']
    def tier(c):return 0 if c<=2 else 1 if c<=6 else 2 if c<=14 else 3
    a=[]
    a.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc"><title id="title">Engineering Activity City — {esc(data["user"])}</title><desc id="desc">{total} contributions across {len(active)} active days, peak {peak["count"]} on {peak["date"]}. Each lit building is one active day; height is square-root scaled. Full calendar below.</desc>')
    a.append('''<defs>
    <linearGradient id="background" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#02060e"/><stop offset=".5" stop-color="#080c1b"/><stop offset="1" stop-color="#060517"/></linearGradient>
    <radialGradient id="violet"><stop stop-color="#6a2cdf" stop-opacity=".34"/><stop offset="1" stop-color="#6a2cdf" stop-opacity="0"/></radialGradient>
    <radialGradient id="cyan"><stop stop-color="#087dba" stop-opacity=".36"/><stop offset="1" stop-color="#087dba" stop-opacity="0"/></radialGradient>
    <linearGradient id="plinth" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#142840"/><stop offset=".48" stop-color="#061127"/><stop offset="1" stop-color="#20153d"/></linearGradient>
    <linearGradient id="baseedge" x1="0" x2="1" y1="0" y2="1"><stop stop-color="#174564"/><stop offset=".5" stop-color="#070c1d"/><stop offset="1" stop-color="#5c3884"/></linearGradient>
    <linearGradient id="rim"><stop stop-color="#58f7ed"/><stop offset=".5" stop-color="#778aff"/><stop offset="1" stop-color="#f088fb"/></linearGradient>
    <pattern id="grid" width="38" height="38" patternUnits="userSpaceOnUse"><path d="M0 38V0H38" fill="none" stroke="#6b9ed1" stroke-opacity=".06"/></pattern>
    <filter id="blur"><feGaussianBlur stdDeviation="14"/></filter><radialGradient id="pool"><stop stop-color="#28d9e9" stop-opacity=".26"/><stop offset=".48" stop-color="#2456ad" stop-opacity=".12"/><stop offset="1" stop-color="#2456ad" stop-opacity="0"/></radialGradient>
    <filter id="glow" x="-70%" y="-100%" width="240%" height="300%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    ''')
    for i,c in enumerate(colors):
        a.append(f'<linearGradient id="left{i}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{c}" stop-opacity=".9"/><stop offset=".18" stop-color="#18375c"/><stop offset=".62" stop-color="{c}" stop-opacity=".36"/><stop offset="1" stop-color="#081528"/></linearGradient><linearGradient id="right{i}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#17233c"/><stop offset=".32" stop-color="{c}" stop-opacity=".63"/><stop offset=".57" stop-color="#0c1b36"/><stop offset="1" stop-color="{c}" stop-opacity=".21"/></linearGradient><linearGradient id="roof{i}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#efffff"/><stop offset=".3" stop-color="{c}"/><stop offset="1" stop-color="#273c68"/></linearGradient>')
    a.append('</defs><rect width="1400" height="820" rx="23" fill="url(#background)" stroke="#6479b7" stroke-opacity=".34"/><ellipse cx="1050" cy="326" rx="530" ry="360" fill="url(#violet)"/><ellipse cx="320" cy="465" rx="520" ry="335" fill="url(#cyan)"/><rect width="1400" height="820" rx="23" fill="url(#grid)"/>')
    a.append('<g font-family="Arial,Helvetica,sans-serif">')
    a.append(tx(51,45,'VIVEK TEJA RAVULA',18,'#8fefff',700,space=3))
    a.append(tx(48,102,'Engineering Activity City',49,'#f4f9ff',800))
    a.append(tx(51,135,'A year of work, translated into an illuminated skyline.',19,'#a8bbd7'))
    for x,val,label in [(850,total,'CONTRIBUTIONS'),(1040,len(active),'ACTIVE DAYS'),(1216,peak['count'],'PEAK DAY')]:
        a.append(f'<path d="M{x-14} 36V124" stroke="#6986b8" stroke-opacity=".45"/><path d="M{x-14} 36h35" stroke="url(#rim)" stroke-width="2"/>')
        a.append(tx(x,86,val,41,'#e5faff',800));a.append(tx(x,109,label,12,'#a4bedb',700,space=1.1))
    # District plinth: empty lots remain distinct, only active dates receive buildings.
    corners=[X(-.6,-.6),X(cols-.4,-.6),X(cols-.4,rows-.4),X(-.6,rows-.4)]
    a.append('<ellipse cx="700" cy="525" rx="600" ry="132" fill="url(#pool)"/><g fill="none" stroke="#48baf4" stroke-opacity=".13"><ellipse cx="700" cy="542" rx="566" ry="96"/><ellipse cx="700" cy="542" rx="594" ry="105"/><ellipse cx="700" cy="542" rx="622" ry="114"><animate attributeName="stroke-opacity" values=".05;.19;.05" dur="6s" repeatCount="indefinite"/></ellipse></g>')
    a.append(poly([(x,y+28) for x,y in corners],'#00020a',opacity=.74))
    a.append(poly([corners[1],corners[2],(corners[2][0],corners[2][1]+14),(corners[1][0],corners[1][1]+14)],'url(#baseedge)','#4e7b9c',1))
    a.append(line((corners[1][0],corners[1][1]+9),(corners[2][0],corners[2][1]+9),'#aa76ff',1.4,.7))
    a.append(poly([corners[3],corners[2],(corners[2][0],corners[2][1]+14),(corners[3][0],corners[3][1]+14)],'url(#baseedge)','#4e7b9c',1))
    a.append(line((corners[3][0],corners[3][1]+9),(corners[2][0],corners[2][1]+9),'#42c8f8',1.4,.68))
    a.append(poly(corners,'url(#plinth)','url(#rim)',2))
    # lanes and active-day chronological paths
    for c in range(cols+1):a.append(line(X(c-.5,-.5),X(c-.5,rows-.5),'#6389c5',1,.32))
    for r in range(rows+1):a.append(line(X(-.5,r-.5),X(cols-.5,r-.5),'#6389c5',1,.32))
    positions=[]
    for i,d in enumerate(active):
        r,c=divmod(i,cols)
        if r%2:c=cols-1-c
        positions.append((c,r,d))
    if len(positions)>1:
        pts=[X(c,r) for c,r,d in positions];path='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)
        a.append(f'<path d="{path}" fill="none" stroke="#4be5ff" stroke-width="3" stroke-opacity=".17"/><path d="{path}" fill="none" stroke="#b6f7ff" stroke-width="2.2" stroke-dasharray="9 58" opacity=".72"><animate attributeName="stroke-dashoffset" values="0;-134" dur="8s" repeatCount="indefinite"/></path>')
    # Back-to-front drawing order keeps architecture coherent.
    for c,r,d in sorted(positions,key=lambda z:(sum(z[:2]),z[0])):
        count=d['count'];k=tier(count);col=colors[k];x,y=X(c,r)
        w=dx*.35;v=dy*.35
        height=(22+133*math.sqrt(count/maxcount))*min(1,dx/55)
        b=[(x,y-v),(x+w,y),(x,y+v),(x-w,y)]
        t=[(xx,yy-height) for xx,yy in b]
        a.append(f'<g><title>{esc(d["date"])} — {count} contribution{"s" if count!=1 else ""}</title>')
        # raised glass podium and reflected light
        a.append(poly([(x,y-v*1.42),(x+w*1.32,y),(x,y+v*1.42),(x-w*1.32,y)],'#122f40',col,1.2,.8))
        a.append(poly([b[3],b[2],(b[2][0],b[2][1]+5),(b[3][0],b[3][1]+5)],'#0b142c',col,.6))
        a.append(poly([t[3],t[2],b[2],b[3]],f'url(#left{k})',col,.8))
        a.append(poly([t[2],t[1],b[1],b[2]],f'url(#right{k})',col,.8))
        # Oblique light refraction across the left glazing, no extra data height.
        a.append(poly([(x-w,y-height),(x-w*.18,y-height+v*.82),(x-w*.5,y-height*.44+v*.5),(x-w,y-height*.31)],'#e4ffff',opacity=.075))
        a.append(poly([(x+w*.71,y-height+v*.29),(x+w,y-height),(x+w,y-height*.34),(x+w*.71,y-height*.42+v*.29)],col,opacity=.11))
        # glazing ribs and light-filled windows; building height alone encodes metric.
        floors=max(2,min(10,round(height/13)))
        for f in range(1,floors):
            yy=y-height+height*f/floors
            a.append(line((x-w,yy),(x,yy+v),col,.8,.54))
            a.append(line((x,yy+v),(x+w,yy),col,.7,.34))
            for j in (1,2):
                z=j/3;xx=x-w+w*z;yyy=yy+v*z
                a.append(line((xx,yyy+2),(xx,yyy+5),'#d5f7ff',.85,.63 if (f+j+c+r)%3 else .27))
        for f in (.25,.72):
            a.append(line((x-w+w*f,y+v*f-height),(x-w+w*f,y+v*f),'#d9f9ff',.65,.28))
            a.append(line((x+w*f,y+v*(1-f)-height),(x+w*f,y+v*(1-f)),'#d9f9ff',.7,.19))
        a.append(poly(t,f'url(#roof{k})',col,1.1))
        a.append(poly([(x,y-height-v*.58),(x+w*.55,y-height),(x,y-height+v*.58),(x-w*.55,y-height)],'#142740','#ddffff',.65,.7))
        a.append(line(t[3],t[2],'#edfaff',1.5,.84));a.append(line(t[2],b[2],col,1.5,.85))
        a.append(f'<circle cx="{x:.2f}" cy="{y-height:.2f}" r="{2.4 if count>=7 else 1.3}" fill="{col}" filter="url(#glow)"><animate attributeName="opacity" values=".55;1;.55" dur="{3.2+(c+r)%4*.55:.2f}s" begin="-{(c*3+r)%7*.37:.2f}s" repeatCount="indefinite"/></circle>')
        a.append('</g>')
    if active:
        c,r,d=next(z for z in positions if z[2]==peak);x,y=X(c,r);h=(22+133*math.sqrt(d['count']/maxcount))*min(1,dx/55)
        a.append(f'<path d="M{x:.2f} {y-h-5:.2f}v-20" stroke="#ffd078" stroke-width="1.2" stroke-dasharray="2 3"/>')
        a.append(tx(x,y-h-30,str(peak['count'])+' • '+peak['date'][5:],14,'#ffe2a9',700,'middle'))
    a.append(tx(51,172,'ACTIVE DAYS · CHRONOLOGICAL CITY',13,'#84a7d3',700,space=1.5))
    # Calendar below preserves inactive dates and the actual full time sequence.
    a.append('<rect x="36" y="657" width="1328" height="143" rx="12" fill="#060d1c" fill-opacity=".83" stroke="#7398d8" stroke-opacity=".23"/>')
    a.append(tx(56,684,'FULL CONTRIBUTION CALENDAR',15,'#d4e7ff',700,space=1.3))
    start=dt.date.fromisoformat(days[0]['date']);offset=(start.weekday()+1)%7
    for i,d in enumerate(days):
        ix=i+offset;week,row=divmod(ix,7);x=58+week*15.2;y=697+row*11.4
        fill=colors[tier(d['count'])] if d['count'] else '#15243a'
        a.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="11.6" height="8.5" rx="1.8" fill="{fill}" opacity="{.97 if d["count"] else .75}"><title>{d["date"]}: {d["count"]}</title></rect>')
    a.append(tx(922,684,'BUILDING HEIGHT & COLOR',15,'#d4e7ff',700,space=1.1))
    for i,(col,label) in enumerate(zip(colors,['1–2','3–6','7–14','15+'])):
        x=925+i*102;a.append(f'<rect x="{x}" y="704" width="18" height="18" rx="3" fill="{col}"/>');a.append(tx(x+25,718,label,15,'#dfefff',700))
    a.append(tx(925,748,'Height = square-root scale · one tower per active day',13,'#9fb5d0'))
    a.append(tx(925,772,f'{days[0]["date"]}  →  {days[-1]["date"]}',13,'#9fb5d0'))
    a.append('</g></svg>')
    return ''.join(a)

def main():
    p=argparse.ArgumentParser();p.add_argument('--live',action='store_true');p.add_argument('--user',default='vivekteja0308-007');p.add_argument('--data',type=Path,default=DEFAULT_DATA);p.add_argument('--output',type=Path,default=DEFAULT_SVG);args=p.parse_args()
    if args.live:data=fetch_live(args.user)
    else:data=validate(json.loads(args.data.read_text(encoding='utf-8')))
    svg=render(data);args.output.parent.mkdir(parents=True,exist_ok=True);args.data.parent.mkdir(parents=True,exist_ok=True)
    if args.live:
        tmp=args.data.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');tmp.replace(args.data)
    tmp=args.output.with_suffix('.tmp');tmp.write_text(svg,encoding='utf-8');tmp.replace(args.output)
    print(f'{len(data["days"])} days, {sum(d["count"] for d in data["days"])} contributions, {sum(d["count"]>0 for d in data["days"])} lit buildings')
if __name__=='__main__':main()
