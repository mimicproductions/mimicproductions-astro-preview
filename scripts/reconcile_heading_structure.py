from paths import ROOT
from bs4 import BeautifulSoup
from collections import Counter
import json,re
root=ROOT/'src/data';norm=lambda s:re.sub(r'\s+',' ',s).strip();baseline={x['slug']:x for x in json.loads((root/'seo-baseline.json').read_text())};footer=BeautifulSoup((root/'footer.html').read_text(),'html.parser');foot=Counter((x.name,norm(x.get_text(' ',strip=True))) for x in footer.select('h1,h2,h3'));count=0
for r in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'lxml');expected=Counter((tag,norm(t)) for tag,t in baseline[r['slug']]['headings'])
 if '@@FOOTER@@' in d['body']:expected-=foot
 n=0
 for x in s.select('h1,h2,h3'):
  key=(x.name,norm(x.get_text(' ',strip=True)))
  if expected[key]>0:expected[key]-=1
  else:
   x.name='p';x['class']=x.get('class',[])+['mp-card-title'];n+=1
 if n:d['body']=''.join(str(x) for x in s.body.contents);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')));count+=n
print('Preserved original heading counts; presentation-only card titles:',count)
