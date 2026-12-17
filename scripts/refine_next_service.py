from paths import ROOT
from bs4 import BeautifulSoup
from collections import Counter
import json,re
root=ROOT/'src/data';routes=json.loads((root/'routes.json').read_text());by={x['slug']:x for x in routes}
chain=['ai-avatars','3d-body-scanning','photo-realistic-3d-character-models','body-and-facial-rigging','motion-capture','3d-animation','3d-hair-and-clothing','realtime-integration','3d-rendering-services']
names=['AI Avatars','Scanning','Character Modeling','Face & Body Rigging','Motion Capture','Animation','Hair & Clothing','Realtime Integration','Rendering'];labels=dict(zip(chain,names));categories=sorted({r['slug'].split('/')[1] for r in routes if r['slug'].startswith('services/')});report=[]
for r in routes:
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');m=s.select_one('main')
 if not m or 'mp-solution-page' not in m.get('class',[]):continue
 before=Counter((x.name,x.get_text(' ',strip=True)) for x in m.select('h1,h2,h3'));slug=r['slug'];dest=chain[(chain.index(slug)+1)%len(chain)] if slug in chain else '3d-body-scanning'
 if slug.startswith('services/'):
  _,category,industry=slug.split('/');nxt=categories[(categories.index(category)+1)%len(categories)];candidate='services/'+nxt+'/'+industry;dest=candidate if candidate in by else '3d-body-scanning'
 label=labels.get(dest,dest.split('/')[1].replace('-',' ').title() if dest.startswith('services/') else 'Scanning')
 for old in m.select('.mp-next-service'):
  for heading in list(old.select('h2,h3,.mp-next-service-intro')):m.append(heading.extract())
  old.decompose()
 for sec in m.find_all('section',recursive=False):
  if not sec.select_one('img,video,.mp-content-cards,.mp-project-showcase,form,details,.mp-hero-copy') and 'mp-bottom-cta' not in sec.get('class',[]):sec['class']=list(dict.fromkeys(sec.get('class',[])+['mp-centered-editorial']))
 for x in list(m.find_all('p')):
  if re.fullmatch(r'Next services?',x.get_text(' ',strip=True),re.I):x.decompose()
 card=s.new_tag('section',attrs={'class':'mp-next-service','aria-label':'Next service'});inner=s.new_tag('div',attrs={'class':'mp-next-service-inner'});k=s.new_tag('p',attrs={'class':'mp-next-service-label'});k.string='Next service';a=s.new_tag('a',attrs={'class':'mp-next-service-button','href':'@@BASE@@/'+dest});a.string=label;inner.extend([k,a]);card.append(inner)
 for heading in list(m.select('h2,h3')):
  if heading.get_text(' ',strip=True).casefold()==label.casefold() or dest=='realtime-integration' and heading.get_text(' ',strip=True)=='Realtime':
   a.clear();a.append(heading.extract());break
 # Remove the obsolete empty link and standalone destination copy from the legacy connector.
 for aold in list(m.select('a.mp-content-link,a.mp-pill')):
  if aold.get('href')=='@@BASE@@/'+dest and not aold.find_parent(class_='mp-bottom-cta') and not aold.find_parent(class_='mp-hero-copy'):
   sec=aold.find_parent('section')
   if sec and not sec.select_one('img,video,.mp-project-showcase') and not aold.select_one('h1,h2,h3'):aold.decompose()
 for para in list(m.find_all('p')):
  text=para.get_text(' ',strip=True)
  if text==label and not para.select_one('a'):para.decompose()
  elif text.startswith('Start your ') and 'journey with Mimic' in text:inner.insert(0,para.extract());para['class']=['mp-next-service-intro']
 for sec in list(m.find_all('section')):
  if not sec.get_text(strip=True) and not sec.select_one('img,video,form,details,iframe'):sec.decompose()
 if slug=='ai-avatars' and not inner.select_one('.mp-next-service-intro'):
  intro=s.new_tag('p',attrs={'class':'mp-next-service-intro'});intro.string='Start your AI Avatar journey with Mimic.';inner.insert(0,intro)
 excluded='.mp-hero-copy,.mp-bottom-cta,.mp-portfolio-section,.mp-project-showcase,.mp-content-cards,.mp-content-projects,.mp-recovered-content,.mp-service-extra-content,.mp-service-faqs,details,.mp-next-service-intro,.mp-film-credits-section'
 excluded_ids={id(x) for x in m.select(excluded)}
 paragraphs=[x for x in m.find_all('p') if x.get_text(strip=True) and not x.has_attr('role') and not any(id(a) in excluded_ids for a in [x,*x.parents])]
 if paragraphs:
  last=paragraphs[-1]
  while last.parent is not m:last=last.parent
  last.insert_after(card)
 else:
  anchor=m.select_one('.mp-portfolio-section,.mp-bottom-cta');anchor.insert_before(card) if anchor else m.append(card)
 assert before==Counter((x.name,x.get_text(' ',strip=True)) for x in m.select('h1,h2,h3')),slug
 d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')));report.append({'slug':slug,'next':dest,'label':label})
(root/'next-service-report.json').write_text(json.dumps(report,indent=2));print('Next-service sections:',len(report))
