from paths import ROOT
from bs4 import BeautifulSoup
import json
root=ROOT/'src/data'
for r in json.loads((root/'routes.json').read_text()):
 path=root/'pages'/r['file'];d=json.loads(path.read_text());s=BeautifulSoup(d['body'],'html.parser');main=s.select_one('main.mp-service-static')
 if not main:continue
 for x in main.select('[dir]'):x.attrs.pop('dir',None)
 scene=main.select_one('.mp-scene');h1=main.select_one('h1')
 if scene and h1 and not h1.find_parent(class_='mp-scene'):
  parent=h1.parent;scene.select_one('.mp-scene-copy').insert(0,h1.extract())
  if not parent.get_text(strip=True):parent.decompose()
  for p in scene.select('.mp-hero-statement'):p['class']=[x for x in p['class'] if x!='mp-hero-statement']
 elif h1 and not scene:
  sec=h1.find_parent('section');sec['class']=list(dict.fromkeys(sec.get('class',[])+['mp-service-hero']))
 d['body']=str(s);path.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
