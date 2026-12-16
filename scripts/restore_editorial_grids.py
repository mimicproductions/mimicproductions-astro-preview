from paths import ROOT
from bs4 import BeautifulSoup
import json
root=ROOT/'src/data';count=0
for r in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');m=s.select_one('main')
 if not (set(m.get('class',[]))&{'mp-solution-page','mp-clean-static','mp-about'} or r['slug']=='contact-mimic-productions'):continue
 m['class']=list(dict.fromkeys(m.get('class',[])+['mp-grid-layout']))
 for sec in m.select('.mp-centered-copy-section,.mp-unified-copy'):sec['class']=[x for x in sec.get('class',[]) if x not in ['mp-centered-copy-section','mp-unified-copy']]
 for inner in m.select('.mp-prose-section>.mp-text-inner'):
  body=inner.select_one('.mp-prose-body')
  if body is not None and not body.get_text(strip=True):inner['class']=list(dict.fromkeys(inner.get('class',[])+['mp-prose-wide']))
 for sec in m.select('.mp-story-section'):
  media=sec.select_one('.mp-story-media');sec['data-layout']= 'gallery' if media and len(media.select('figure'))>1 else 'feature' if media else 'copy'
  if not media:
   copy=sec.select_one('.mp-story-copy')
   if copy:
    copy['class']=list(dict.fromkeys(copy.get('class',[])+['mp-copy-grid']))
    for h in list(copy.find_all(['h2','h3'],recursive=False)):
     card=s.new_tag('div',attrs={'class':'mp-editorial-copy-card'});h.insert_before(card);card.append(h.extract())
     following=card.find_next_sibling()
     while following and following.name not in ['h2','h3']:
      nxt=following.find_next_sibling();card.append(following.extract());following=nxt
 d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')));count+=1
print('Grid layouts:',count)
