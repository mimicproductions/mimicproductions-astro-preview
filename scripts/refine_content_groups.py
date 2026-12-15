import json,re,pathlib
from paths import ROOT
from bs4 import BeautifulSoup
for p in (ROOT/'src/data/pages').glob('*.json'):
 d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');changed=False
 for box in s.select('.mp-content-copy'):
  children=list(box.find_all(recursive=False));numeric=[x for x in children if re.fullmatch(r'\d{2}',x.get_text(strip=True))]
  if len(numeric)>=2:
   cards=s.new_tag('div',attrs={'class':'mp-content-cards'});dest=None
   for x in children:
    if x in numeric:
     dest=s.new_tag('article',attrs={'class':'mp-content-card'});cards.append(dest)
    if dest:
     if x in numeric:x['class']=x.get('class',[])+['mp-content-number']
     dest.append(x.extract())
   box.parent.append(cards);changed=True
  links=box.select(':scope > .mp-content-link')
  if len(links)>=2:
   grid=s.new_tag('div',attrs={'class':'mp-content-projects'})
   for a in links:grid.append(a.extract())
   box.parent.append(grid);changed=True
  first=box.select_one(':scope > .mp-flow-copy')
  if first and not first.select_one('h1,h2,h3') and len(first.get_text(strip=True))<65:
   first['class']=first.get('class',[])+['mp-content-eyebrow'];changed=True
 if changed:d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
