from pathlib import Path
from math import sin,cos,pi
import html
OUT=Path("assets/prism");OUT.mkdir(parents=True,exist_ok=True)
def card(name,title,sub,body,w=1000,h=320,light=False):
    bg1,bg2,ink,muted=("#f8fbff","#e2ebff","#19274d","#596b8f") if light else ("#071634","#24134d","#f4f8ff","#c2caf0")
    s=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(title)}"><defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></linearGradient><linearGradient id="spectrum" x1="0" x2="1" y1="0" y2="1"><stop stop-color="#45d9ff"/><stop offset=".3" stop-color="#6c72ff"/><stop offset=".58" stop-color="#d85bdb"/><stop offset=".8" stop-color="#ff8eaa"/><stop offset="1" stop-color="#f9cd75"/></linearGradient><linearGradient id="glass" x1="0" x2="1" y1="0" y2="1"><stop stop-color="#fff" stop-opacity=".88"/><stop offset=".45" stop-color="#72c9f9" stop-opacity=".25"/><stop offset="1" stop-color="#bda0ff" stop-opacity=".65"/></linearGradient><radialGradient id="halo"><stop stop-color="#90e5ff" stop-opacity=".5"/><stop offset="1" stop-color="#96a5ff" stop-opacity="0"/></radialGradient><filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter><style>@media(prefers-reduced-motion:reduce){{.motion{{display:none}}}}</style></defs><rect width="{w}" height="{h}" rx="25" fill="url(#bg)"/><ellipse cx="{w*.8}" cy="{h*.48}" rx="{w*.43}" ry="{h*.6}" fill="url(#halo)"/><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="25" fill="none" stroke="#b8cee7" stroke-opacity=".65"/><g font-family="Arial,sans-serif"><text x="28" y="38" font-size="24" fill="{ink}" font-weight="bold">{html.escape(title)}</text><text x="29" y="62" font-size="13.5" fill="{muted}">{html.escape(sub)}</text>{body}</g></svg>'''
    (OUT/name).write_text(s,encoding="utf-8")
def label(x,y,t,light=False,size=17): return f'<text x="{x}" y="{y}" fill="{"#172b58" if light else "#f0f3ff"}" font-size="{size}" font-weight="bold" text-anchor="middle">{html.escape(t)}</text>'
def orb(x,y,r,c):
 return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" fill-opacity=".16" stroke="{c}" stroke-width="1.5"/><circle class="motion" cx="{x}" cy="{y}" r="{r*.53}" fill="{c}" filter="url(#glow)"><animate attributeName="opacity" values=".45;1;.45" dur="3s" repeatCount="indefinite"/></circle><circle cx="{x}" cy="{y}" r="3" fill="#fff"/>'
def pulse(d,c,delay=0):
 return f'<path d="{d}" stroke="{c}" stroke-opacity=".42" stroke-width="2.5" fill="none"/><path class="motion" d="{d}" stroke="{c}" stroke-width="4" stroke-dasharray="8 100" fill="none" filter="url(#glow)"><animate attributeName="stroke-dashoffset" from="0" to="-216" begin="{delay}s" dur="4s" repeatCount="indefinite"/></path>'
# Identity / water horizon — horizontal wedge with light rays and restrained typography
b='<path d="M0 194C170 135 308 247 473 196S826 139 1000 213V280H0Z" fill="#e2ffff" fill-opacity=".22"/>'
for i in range(5):
 b+=f'<path d="M0 {180+i*15} Q180 {141+i*15} 340 {192+i*15} T700 {177+i*15} T1000 {193+i*15}" fill="none" stroke="#b2c3fc" stroke-opacity=".28" width="2"/>'
b+='<path d="M680 90L871 24 945 179 757 226Z" fill="url(#glass)" stroke="#e3f0ff" stroke-width="2"/><path d="M680 90L757 226 698 229 620 120Z" fill="#9779e9" fill-opacity=".65"/><path d="M871 24L945 179 757 226Z" fill="url(#spectrum)" fill-opacity=".48"/>'
b+='<g class="motion"><path d="M654 105L851 40 930 185" fill="none" stroke="#ffffff" stroke-width="3" stroke-dasharray="26 300"><animate attributeName="stroke-dashoffset" from="0" to="-326" dur="5s" repeatCount="indefinite"/></path></g><text x="35" y="135" font-size="56" font-weight="bold" letter-spacing="-2" fill="#fff">VIVEK TEJA</text><text x="39" y="164" font-size="19" letter-spacing="2" fill="#cddcff">RAVULA · AI ENGINEERING</text><text x="39" y="224" font-size="17" fill="#f2d9ff">Build intelligent systems. Make meaningful impact.</text>'
card("identity.svg","PRISM","AI engineering / full-stack development",b,h=280)
# Morvin: luminous organic network
cols=["#39ceef","#b784ff","#ed88b5","#f5c474","#51e3bf"];pos=[(150,174),(345,110),(345,244),(650,174),(845,174)]
b=""
for (x,y),(xx,yy),i in [(pos[0],pos[1],0),(pos[0],pos[2],1),(pos[1],pos[3],2),(pos[2],pos[3],3),(pos[3],pos[4],4)]:
 b+=pulse(f"M{x} {y} Q{(x+xx)/2} {y+45} {xx} {yy}",cols[i],i*.3)
for (x,y),t,c in zip(pos,["Intent","Reason / research","Specialist","Verification","Response"],cols):
 b+=orb(x,y,33,c)+label(x,y+55,t,size=17)
card("morvin.svg","Morvin-Axon","Concept architecture · autonomous collaboration",b,h=315)
# Individual projects — unique motifs
b='<g transform="translate(220 165)">'
for i,r in enumerate([93,74,55,36]):
 b+=f'<ellipse rx="{r}" ry="{r*.45}" transform="rotate({-20+i*12})" fill="none" stroke="{["#2bd8bf","#7d65fe","#ec7ccd","#448fe7"][i]}" stroke-width="3" opacity=".8"/>'
b+='<circle r="19" fill="#e5fbff" stroke="#83d7e2"/><circle class="motion" r="32" fill="none" stroke="#54d5ea" stroke-width="2"><animate attributeName="r" values="32;100;32" dur="4s" repeatCount="indefinite"/><animate attributeName="opacity" values=".7;0;.7" dur="4s" repeatCount="indefinite"/></circle></g>'
card("mindmate.svg","MindMate","Mood context · conversation · reflection",b,w=460,h=276,light=True)
b=""
for x,y,c in [(150,120,"#6ce0ff"),(310,120,"#d094ff"),(230,207,"#f7bd6d")]:
 b+=f'<path d="M{x} {y-28}l42 22v54l-42 24-42-24v-54Z" fill="url(#glass)" stroke="{c}" stroke-width="2"/><path d="M{x} {y-28}l42 22-42 25-42-25Z" fill="{c}" fill-opacity=".55"/><path d="M{x} {y+19}v53" stroke="{c}"/>'
b+=pulse("M190 139H268 M184 174L230 207 275 174","#f3b6ff")
card("nexa.svg","NEXA","Plan · agents · collaborative decisions",b,w=460,h=276)
b='<circle cx="238" cy="171" r="68" fill="#ff975b" stroke="#ffc27c" stroke-width="4"/><circle cx="238" cy="171" r="48" fill="#f6c551"/><path d="M160 144Q238 35 312 144T400 157" stroke="#ec6c8f" stroke-width="6" fill="none" filter="url(#glow)"/><path class="motion" d="M170 150Q231 43 308 148T398 152" stroke="#f9cf6b" stroke-dasharray="8 65" stroke-width="5" fill="none"><animate attributeName="stroke-dashoffset" from="0" to="-146" dur="3s" repeatCount="indefinite"/></path><path d="M40 237l40-9 30-22 40 11 35-33 38 12 33-42 42 25 42-48" stroke="#5742b2" fill="none" stroke-width="2"/>'
card("solar.svg","Solar Flare Forecasting","X-ray observations · time series",b,w=460,h=276,light=True)
b=""
nodes=[(85,206),(110,112),(230,164),(340,105),(363,224)]
for i,j in [(0,1),(0,2),(1,2),(2,3),(2,4),(3,4),(1,3)]: b+=pulse("M%d %dL%d %d"%(*nodes[i],*nodes[j]),"#66d9e8",(i+j)*.2)
for i,(x,y) in enumerate(nodes):b+=orb(x,y,17,cols[i])
card("dsa.svg","DSA Optimization","Algorithms · complexity · verification",b,w=460,h=276)
# Toolkit: radial celestial constellation with labeled nodes
b='<circle cx="500" cy="190" r="100" fill="url(#glass)" fill-opacity=".32" stroke="#bfa6ea"/><ellipse cx="500" cy="190" rx="190" ry="95" transform="rotate(-15 500 190)" fill="none" stroke="#897cdd"/>'+orb(500,190,52,"#826bff")+label(500,197,"ENGINEERING",True,14)
labs=[("AI / ML",500,95),("Agents",735,127),("Frontend",755,250),("Backend",500,292),("Cloud",245,250),("Algorithms",265,127)]
for i,(t,x,y) in enumerate(labs):
 c=cols[i%5];b+=pulse(f"M500 190 Q{(x+500)/2} {y-12} {x} {y}",c,i*.2)+orb(x,y,19,c)+label(x,y+32,t,True,16)
card("skills.svg","The skill constellation","Connected domains, not skill-score claims",b,h=350,light=True)
# Roadmap flowing river, different composition
b='<path d="M55 221C180 53 260 300 392 158S613 270 723 121 840 158 944 104" fill="none" stroke="url(#spectrum)" stroke-width="34" stroke-linecap="round" opacity=".54"/>'
b+=pulse("M55 221C180 53 260 300 392 158S613 270 723 121 840 158 944 104","#ffffff")
for i,(x,y,t) in enumerate([(105,181,"Learn"),(280,220,"Build"),(420,137,"Evaluate"),(675,164,"Deliver"),(895,124,"Iterate")]):
 b+=orb(x,y,22,cols[i])+label(x,y+44,t,size=18)
card("roadmap.svg","A river of continuous engineering","2027 goals · learning, delivery and improvement",b,h=290)
