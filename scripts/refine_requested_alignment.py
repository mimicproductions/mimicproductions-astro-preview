from paths import ROOT
from bs4 import BeautifulSoup
from collections import Counter
import json
root=ROOT/'src/data';count=0
for route in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/route['file'];d=json.loads(p.read_text())
 if 'mp-solution-page' not in d['body'] and route['slug']!='about-mimic-productions':continue
 s=BeautifulSoup(d['body'],'html.parser');main=s.select_one('main');before=Counter((x.name,x.get_text(' ',strip=True)) for x in main.select('h1,h2,h3') if x.get_text(strip=True));changed=False
 for sec in main.find_all('section',recursive=False):
  if route['slug']=='about-mimic-productions':
   sec['class']=[x for x in sec.get('class',[]) if x!='mp-centered-copy-section'];continue
  if sec.select_one('.mp-hero-copy,img,video,.mp-content-cards,.mp-project-showcase,.mp-client-logos,details,form') or 'mp-bottom-cta' in sec.get('class',[]):continue
  if sec.select_one('h2') and sec.select_one('p'):
   sec['class']=list(dict.fromkeys(sec.get('class',[])+['mp-centered-copy-section']));count+=1;changed=True
 if route['slug']=='3d-character-services':
  for sec in main.select('.mp-character-stage:has(video),.mp-character-showreel'):
   sec['class']=list(dict.fromkeys(sec.get('class',[])+['mp-autoplay-film-section']))
   for v in sec.select('video'):
    v.attrs.pop('controls',None)
    for a in ['autoplay','muted','loop','playsinline','data-studio-autoplay']:v[a]=''
    v['preload']='metadata'
   for block in sec.select('.mp-content-copy > .mp-copy-block'):
    if len(block.find_all('p',recursive=False))>1:block['class']=list(dict.fromkeys(block.get('class',[])+['mp-pipeline-paragraphs']))
   changed=True
 if route['slug']=='motion-capture':
  for sec in main.select('.mp-story-section'):
   sec['class']=list(dict.fromkeys(sec.get('class',[])+['mp-motion-gallery-section']))
  for gallery in list(main.select('.mp-recovered-grid')):
   if gallery.select_one('.mp-film-credit'):continue
   images=gallery.find_all('img',recursive=False)
   if not images:continue
   host=gallery.find_parent('section');previous=host.find_previous_sibling('section');target=previous.select_one('.mp-content-inner') if previous and previous.select_one('h2') and 'Credits' in previous.get_text() else gallery
   grid=s.new_tag('div',attrs={'class':'mp-film-credits-grid'})
   for image in images:
    caption=image.find_next_sibling('p');f=s.new_tag('figure',attrs={'class':'mp-film-credit'});f.append(image.extract())
    if caption:cap=s.new_tag('figcaption');cap.string=caption.get_text(' ',strip=True);caption.decompose();f.append(cap)
    grid.append(f)
   if target is not gallery:
    target.append(grid);previous['class']=list(dict.fromkeys(previous.get('class',[])+['mp-film-credits-section']))
    rest=s.new_tag('div',attrs={'class':'mp-credits-next'})
    for node in list(gallery.children):
     if str(node).strip():rest.append(node.extract())
    if rest.get_text(strip=True):target.append(rest)
    host.decompose()
   else:gallery.insert(0,grid)
  changed=True
 if route['slug']=='about-mimic-productions':
  history=main.select_one('.mp-about-founder-history');gallery=main.select_one('.mp-about-history-images')
  if history and gallery:
   biography=next((x for x in history.find_all('div',recursive=False) if x is not gallery),None)
   if biography:
    biography['class']=list(dict.fromkeys(biography.get('class',[])+['mp-about-founder-biography']));history.insert(0,biography.extract())
    for a in list(biography.select('a[href*="linkedin.com"]')):
     if a.parent is biography:a.decompose()
     else:a['class']=[x for x in a.get('class',[]) if x!='mp-pill']
   for img in list(gallery.find_all('img',recursive=False)):
    f=s.new_tag('figure');img.wrap(f);cap=s.new_tag('figcaption');cap.string=img.get('alt','');f.append(cap)
   changed=True
 if changed:
  assert before==Counter((x.name,x.get_text(' ',strip=True)) for x in main.select('h1,h2,h3') if x.get_text(strip=True)),route['slug']
  d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
print('Centered text sections:',count)
