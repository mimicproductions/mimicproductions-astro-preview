from paths import ROOT
from bs4 import BeautifulSoup
from collections import Counter
import json
root=ROOT/'src/data';report=[]
for r in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');m=s.select_one('main');before=Counter((x.name,x.get_text(' ',strip=True)) for x in m.select('h1,h2,h3'));changed=False
 for grid in m.select('.mp-recovered-grid'):
  images=list(grid.find_all('img',recursive=False))
  if not images:continue
  grid['class']=list(dict.fromkeys(grid.get('class',[])+['mp-even-gallery']))
  for img in images:
   following=img.find_next_sibling();f=s.new_tag('figure',attrs={'class':'mp-even-gallery-item'});img.wrap(f)
   if following and following.name in ['p','a'] and not following.select_one('img'):
    cap=s.new_tag('figcaption');cap.append(following.extract());f.append(cap)
  changed=True
 if 'mp-clean-static' in m.get('class',[]):
  for sec in m.find_all('section',recursive=False):
   if 'mp-prose-section' in sec.get('class',[]) and not sec.select_one('img,video,form'):
    sec['class']=list(dict.fromkeys(sec.get('class',[])+['mp-unified-copy']));changed=True
 if r['slug']=='cn':
  for inner in m.select('.mp-content-split'):
   if inner.select_one('video'):inner['class']=list(dict.fromkeys(inner.get('class',[])+['mp-balanced-media']));changed=True
 if changed:
  assert before==Counter((x.name,x.get_text(' ',strip=True)) for x in m.select('h1,h2,h3')),r['slug']
  d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')));report.append(r['slug'])
(root/'sitewide-alignment-report.json').write_text(json.dumps(report,indent=2));print('Refined pages:',len(report))
