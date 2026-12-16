from paths import ROOT
from bs4 import BeautifulSoup
from copy import copy
from collections import Counter
import json
root=ROOT/'src/data';routes=json.loads((root/'routes.json').read_text());report=[]
fallback=None
for route in routes:
 if route['slug']=='3d-character-services':
  s=BeautifulSoup(json.loads((root/'pages'/route['file']).read_text())['body'],'html.parser');fallback=s.select_one('.mp-character-showreel video').get('poster')
for route in routes:
 p=root/'pages'/route['file'];d=json.loads(p.read_text())
 if 'mp-viewport-hero' not in d['body'] or route['slug'].startswith('post/'):continue
 s=BeautifulSoup(d['body'],'html.parser');hero=s.select_one('.mp-viewport-hero');main=s.select_one('main')
 if not hero or 'mp-editorial-hero' in hero.get('class',[]):continue
 before=Counter((x.name,x.get_text(' ',strip=True)) for x in main.select('h1,h2,h3') if x.get_text(strip=True))
 hero['class']=list(dict.fromkeys(hero.get('class',[])+['mp-cinematic-hero']))
 box=hero.select_one('.mp-hero-copy');media=hero.select_one('.mp-hero-visual')
 if not media:
  media=s.new_tag('div',attrs={'class':'mp-hero-visual'});img=main.select_one('img')
  if img:media.append(copy(img))
  elif fallback:media.append(s.new_tag('img',src=fallback,alt='',attrs={'loading':'eager','decoding':'async'}))
  hero.insert(0,media)
 for img in media.select('img'):img['loading']='eager';img['fetchpriority']='high'
 if box:
  actions=box.select_one('.mp-solution-hero-actions')
  if not actions:
   actions=s.new_tag('div',attrs={'class':'mp-solution-hero-actions'})
   a=s.new_tag('a',href='@@BASE@@/contact-mimic-productions',attrs={'class':'mp-pill mp-hero-primary'});a.string='Discuss your project';actions.append(a)
   section=next((x for x in main.find_all('section',recursive=False) if x is not hero and not x.select_one('.mp-client-logos') and not x.has_attr('hidden')),None)
   if section:
    if not section.get('id'):section['id']='mp-page-details'
    a=s.new_tag('a',href='#'+section['id'],attrs={'class':'mp-pill mp-hero-secondary'});a.string='Explore more';actions.append(a)
   box.append(actions)
  for a in list(box.find_all('a',recursive=False)):
   if 'contact-mimic-productions' in a.get('href',''):a.decompose()
 if route['slug']=='':
  hero['class']=list(dict.fromkeys(hero.get('class',[])+['mp-home-face-hero']))
  for actions in hero.select('.mp-solution-hero-actions'):actions.decompose()
 after=Counter((x.name,x.get_text(' ',strip=True)) for x in main.select('h1,h2,h3') if x.get_text(strip=True))
 if before!=after:raise RuntimeError('Heading parity: '+route['slug'])
 d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')));report.append(route['slug'])
(root/'cinematic-page-slugs.json').write_text(json.dumps(report,indent=2));print('Cinematic page heroes:',len(report))
