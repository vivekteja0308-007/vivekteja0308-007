"""Offline sanity checks for profile structure and locally embedded media."""
import re, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];raw=(root/'README.md').read_text(encoding='utf-8')
errors=[]
def check(ok,msg):
    if not ok:errors.append(msg)
check(len(re.findall(r'<div\b',raw))==raw.count('</div>'),'Unbalanced div alignment wrappers')
required=['neural-identity.gif','engineering-intelligence-lab.gif','technical-intelligence-matrix.gif','engineering-activity-city.gif','evolution-symbols.gif','collaboration-gateway.gif']
for name in required:
    check(f'./assets/{name}' in raw,f'Missing README image: {name}')
    f=root/'assets'/name;check(f.is_file() and f.stat().st_size>0,f'Missing asset: {name}')
for path in re.findall(r'<img\b[^>]*\bsrc="(\./[^"]+)"',raw):
    check((root/path[2:]).is_file(),f'Missing relative image: {path}')
for name in ['engineering-lab','featured-projects','tech-stack','certifications','activity-city','evolution-timeline','connect']:
    check(f'name="{name}"' in raw and f'href="#{name}"' in raw,f'Missing navigation target: {name}')
check('mailto:your-email@example.com' not in raw,'Placeholder email')
check('github-readme-streak-stats.herokuapp.com' not in raw,'Old streak provider')
check('2027 Roadmap' in raw,'Roadmap year missing')
if errors:
    for e in errors:print('FAIL:',e)
    sys.exit(1)
print('PASS: 6 local animated visuals, relative images, navigation, wrappers and key contact/roadmap checks.')
