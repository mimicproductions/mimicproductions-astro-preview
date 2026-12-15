from paths import ROOT
from bs4 import BeautifulSoup
import json,copy
root=ROOT/'src/data'
for r in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');main=s.select_one('main')
 if not main:continue
 touched=False
 if r['slug']=='contact-mimic-productions' and not main.select_one('.mp-contact-layout'):
  rich=[copy.copy(x) for x in main.select('.wixui-rich-text')];notice=copy.copy(main.select_one('.mp-form-notice'))
  if len(rich)==3:
   for block in rich:
    for x in [block,*block.select('*')]:
     for key in list(x.attrs):
      if key not in {'href','target','rel'}:del x[key]
   section=s.new_tag('section',attrs={'class':'mp-contact-layout'});inner=s.new_tag('div',attrs={'class':'mp-content-inner mp-content-split'})
   left=s.new_tag('div',attrs={'class':'mp-content-copy'});rich[0]['class']=['mp-contact-title'];left.append(rich[0])
   details=BeautifulSoup('<p><a href="mailto:info@mimicproductions.com">info@mimicproductions.com</a><br><a href="tel:+493046605444">+49(0)30 466 05 444</a></p><p>MP Mimic Productions GmbH<br>August-Bebel-Str. 26<br>14482, Germany</p>','html.parser')
   for x in list(details.contents):left.append(x)
   right=s.new_tag('div',attrs={'class':'mp-content-copy'})
   for x in rich[1:]:x['class']=['mp-flow-copy'];right.append(x)
   notice['class']=['mp-contact-handoff'];right.append(notice);inner.append(left);inner.append(right);section.append(inner);main.clear();main.append(section);touched=True
 for h in main.select('h2'):
  if len(h.get_text(strip=True))>180:
   h['class']=list(dict.fromkeys(h.get('class',[])+['mp-description-text']));touched=True
 if touched:d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
