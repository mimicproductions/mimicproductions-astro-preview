from paths import ROOT
from bs4 import BeautifulSoup
import json
root=ROOT/'src/data'
for r in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');main=s.select_one('main')
 if not main:continue
 touched=False
 for img in main.select('.mp-viewport-hero img'):
  img['loading']='eager';img['fetchpriority']='high';img['decoding']='async';touched=True
 for svg in list(main.select('svg')):
  if not svg.select_one('path[d],circle,rect,polygon,polyline,line,image,text,use'):
   svg.decompose();touched=True
 if touched:d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
