"""Generate a GitHub-native credential book from explicit public-approved originals.
Never publishes or uploads files; rerun locally and review first.
"""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'certificates'
data=json.loads((FOLDER/'catalog.json').read_text())
chapters={'ai':'Artificial intelligence & agent engineering','cloud':'Cloud and AI platforms','career':'Industry and professional development'}
out=['# Certificate book — Vivek Teja Ravula','','<div align="center"><img src="../assets/prism/book-motion.gif" width="45%" alt="Animated blank archive book turning a page"></div>','','[Return to profile](../README.md)','','This is a credential evidence index. Entries with no approved original are explicitly marked as pending. No certificate images have been manufactured.','']
seen=set()
for key,heading in chapters.items():
 out += [f'## {heading}','']
 for d in (d for d in data if d['chapter']==key):
  ident=d['id']; assert re.fullmatch(r'[a-z0-9-]+',ident) and ident not in seen;seen.add(ident)
  out += [f'<details><summary><b>{d["title"]}</b> — {d["issuer"]}</summary>','']
  if d['public_approved']:
   # Only simple filenames in the dedicated public originals folder.
   name=d['file'];assert name and re.fullmatch(r'[A-Za-z0-9_.-]+',name)
   p=FOLDER/'originals'/name
   assert p.is_file() and not p.is_symlink() and p.stat().st_size<10_000_000
   suffix=p.suffix.lower();assert suffix in {'.png','.jpg','.jpeg','.webp','.pdf'}
   if suffix!='.pdf': out += [f'![Original credential: {d["title"]}](originals/{name})','']
   out += [f'[Open original file](originals/{name})','']
  else: out += [f'**Evidence status:** {d["status"]}. Original has not been approved for public display.','']
  out += ['</details>','']
out += ['---','','Only publish originals you own and have reviewed for public exposure of names, IDs, QR codes and personal details. For PDFs, an approved image preview may be added alongside the original.','']
(FOLDER/'README.md').write_text('\n'.join(out))
