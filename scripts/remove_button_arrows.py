from paths import ROOT
from bs4 import BeautifulSoup
import json,re
root=ROOT/'src/data';changed=0
selectors='button,.wixui-button,.mp-pill,.mp-header-contact,.mp-contact-link,.mp-project-links a,.mp-service-grid a,.mp-blog-grid a,.mp-back,.mp-mega-all'
arrows=re.compile('[↗→←›‹➜➔➝➞➟➠➡⟶⟵↖↘↙]')
for r in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'lxml');n=0
 for a in s.select(selectors):
  for x in list(a.find_all(string=True)):
   if arrows.search(str(x)):x.replace_with(arrows.sub('',str(x)));n+=1
  if 'wixui-button' in a.get('class',[]):
   for x in a.select('svg,[class*="__icon"]'):x.decompose();n+=1
 if n:d['body']=''.join(str(x) for x in s.body.contents);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')));changed+=n
p=root/'header.html';s=p.read_text();s=s.replace(' <span aria-hidden="true">↗</span>','');p.write_text(s)
print('Removed button arrow decorations:',changed)
