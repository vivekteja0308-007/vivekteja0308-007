from pathlib import Path
import html
P=Path("assets/omega")
def svg(name,title,subtitle,body,height=310):
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img" aria-label="{html.escape(title)}"><defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#06101e"/><stop offset="1" stop-color="#101f33"/></linearGradient><linearGradient id="metal" x2="1" y2="1"><stop stop-color="#61354b"/><stop offset=".45" stop-color="#172b44"/><stop offset="1" stop-color="#507697"/></linearGradient><linearGradient id="face" x2="0" y2="1"><stop stop-color="#243c56"/><stop offset="1" stop-color="#0c1c30"/></linearGradient><pattern id="grid" width="38" height="38" patternUnits="userSpaceOnUse"><path d="M38 0H0V38" fill="none" stroke="#77a1c6" stroke-opacity=".09"/></pattern><filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter><style>@media(prefers-reduced-motion:reduce){{.motion{{display:none}}}}</style></defs><rect width="1000" height="{height}" rx="15" fill="url(#bg)"/><rect width="1000" height="{height}" rx="15" fill="url(#grid)"/><rect x="1" y="1" width="998" height="{height-2}" rx="15" fill="none" stroke="#39506a"/><g font-family="Arial,sans-serif"><text x="33" y="38" font-size="26" font-weight="bold" fill="#e8f4ff">{html.escape(title)}</text><text x="33" y="63" font-size="14" fill="#a5bdd2">{html.escape(subtitle)}</text><path d="M33 77H967" stroke="#31495f"/>{body}</g></svg>'''
    (P/name).write_text(svg,encoding="utf-8")
def tile(x,y,w,h,label,sub,color="#61c6ff"):
    return f'<g transform="translate({x} {y})"><path d="M0 0l14 -13h{w}l-14 13z" fill="url(#metal)" stroke="#6685a0"/><path d="M{w} 0l14 -13v{h}l-14 13z" fill="#142741" stroke="#42617c"/><rect width="{w}" height="{h}" rx="4" fill="url(#face)" stroke="#42617c"/><path d="M10 12h26" stroke="{color}" stroke-width="3" filter="url(#glow)"/><text x="{w/2}" y="{h/2+2}" text-anchor="middle" fill="#edf7ff" font-size="17" font-weight="bold">{html.escape(label)}</text><text x="{w/2}" y="{h/2+23}" text-anchor="middle" fill="#abc3d8" font-size="12">{html.escape(sub)}</text></g>'
def link(d,offset=0,color="#5acbff"):
    return f'<path d="{d}" stroke="#385b79" stroke-width="2.4" fill="none"/><path class="motion" d="{d}" stroke="{color}" stroke-width="3" stroke-dasharray="12 40" fill="none" filter="url(#glow)"><animate attributeName="stroke-dashoffset" from="0" to="-104" begin="{offset}s" dur="2.4s" repeatCount="indefinite"/></path>'
body=link("M190 183H240")+link("M390 183H443V116H468",.3)+link("M443 183H468",.6)+link("M443 183V250H468",.9)+link("M618 116H660V183H687",.4)+link("M618 183H687",.7)+link("M618 250H660V183",1)+link("M837 183H863",1.2,"#ff4966")
body+=tile(34,146,142,74,"REQUEST","user intent")+tile(240,146,136,74,"PLANNER","roles / tasks","#ff4966")+tile(468,91,136,50,"RESEARCH","retrieve")+tile(468,158,136,50,"REASON","evaluate")+tile(468,225,136,50,"SPECIALIST","execute")+tile(687,146,136,74,"VERIFY","evidence / checks","#ff4966")+tile(863,146,93,74,"RESULT","output")
svg("agents.svg","From request to collaborative intelligence","Illustrative agent architecture • moving pulses represent information flow",body,310)
body=""
for i,(a,b,c) in enumerate([("GestureForge","Camera → landmarks","3D gestures"),("Media pipeline","Idea → assets","Video assembly"),("Hardware","Sensor → signal","Prototype output"),("AI assistants","Query → context","Generated feedback")]):
 x=31+i*241;body+=tile(x,124,217,91,a,b,"#ff4966" if i%2 else "#5acbff")+f'<text x="{x+108}" y="241" text-anchor="middle" fill="#9cd3ff" font-size="15">{c}</text>'
 if i<3:body+=link(f"M{x+230} 170H{x+241}",i*.2)
svg("builds.svg","Ideas translated into systems","Conceptual pipelines • project details are provided below",body,275)
body=""
for i,(a,b) in enumerate([("DATA","SQL · MongoDB"),("INTELLIGENCE","ML · LLMs"),("SERVICES","FastAPI · Node"),("INTERFACES","React · Three.js"),("DELIVERY","Git · Cloud")]):
 x=28+i*196;body+=tile(x,144,171,96,a,b,"#ff4966" if i==1 else "#61c6ff")
 if i<4:body=link(f"M{x+184} 191H{x+196}",i*.25)+body
svg("toolkit.svg","A connected engineering stack","Data, reasoning, APIs, user experience and deployment",body,290)
body=""
for i,(a,b) in enumerate([("LEARN","AI + systems"),("BUILD","prototype"),("EVALUATE","tests + evidence"),("DELIVER","deployment"),("ITERATE","open source")]):
 x=28+i*196;body+=tile(x,123,171,89,a,b,"#ff4966" if i==2 else "#61c6ff")
 if i<4:body=link(f"M{x+185} 166H{x+196}",i*.3)+body
svg("roadmap.svg","Engineering roadmap","2027 ambitions • no milestones claimed complete",body,255)
