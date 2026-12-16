from paths import ROOT
from bs4 import BeautifulSoup
import json,re
root=ROOT/'src/data';catalog=json.loads((root/'live-gallery-captions.json').read_text());allitems=[v for values in catalog.values() for v in values];report=[]
def key(url):return url.split('/media/')[-1].split('/v1/')[0]
for r in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');m=s.select_one('main');changed=False
 for anchor in list(m.select('.mp-even-gallery > a:has(img)')):
  figure=s.new_tag('figure',attrs={'class':'mp-even-gallery-item'});anchor.wrap(figure);changed=True
 for f in m.select('.mp-even-gallery-item'):
  img=f.select_one('img');matches=[x for x in catalog.get(r['slug'],[])+allitems if (key(x['image'])==key(img.get('src','')) or len(key(x['image']))>35 and key(img.get('src','')).startswith(key(x['image']))) and x['title']]
  if not matches:
   alias={'fc08a3_81d1e5377d19480fbf19e2e12401f041~mv2.jpg':'MARINA ABRAMOVIC','fc08a3_ecda73432f0448ed885ca2e545109665~mv2.jpg':'BATMAN ARKHAM KNIGHT'}.get(key(img.get('src','')))
   if alias:matches=[x for x in catalog.get(r['slug'],[]) if x['title']==alias]
  if not matches:continue
  item=matches[0]
  if not item['description']:continue
  old=f.select_one('figcaption')
  if old:old.decompose()
  cap=s.new_tag('figcaption',attrs={'class':'mp-gallery-project-copy'});title=s.new_tag('p',attrs={'class':'mp-gallery-project-title','role':'heading','aria-level':'3'});title.string=item['title'];desc=s.new_tag('p',attrs={'class':'mp-gallery-project-description'});desc.string=item['description'];cap.extend([title,desc]);f.append(cap);img['alt']=item['title'];f['data-live-project-caption']='';changed=True;report.append({'slug':r['slug'],'title':item['title'],'description':item['description']})
 if r['slug']=='mimicverse':
  hero=m.select_one('.mp-hero-copy');first=next((sec for sec in m.find_all('section',recursive=False) if sec.select_one('h2') and sec.select_one('h2').get_text(' ',strip=True)=='Mimic Minds'),None)
  intro=hero.select_one('p') if hero else None
  if first and intro and 'Mimic Minds transforms' in intro.get_text():
   first.select_one('.mp-content-copy').select_one('h2').find_parent(class_='mp-flow-copy').insert_after(intro.extract())
   overview=m.select_one('h2.mp-description-text');new=s.new_tag('p',attrs={'data-hero-secondary':''});new.string=overview.get_text(' ',strip=True);hero.select_one('h1').insert_after(new)
  brands=[sec for sec in m.find_all('section',recursive=False) if sec.select_one('h2') and sec.select_one('h2').get_text(' ',strip=True).replace('\u200b','').startswith('Mimic ')]
  if brands:
   grid=s.new_tag('div',attrs={'class':'mp-brand-grid'});brands[0].insert_before(grid)
   for sec in brands:sec['class']=list(dict.fromkeys(sec.get('class',[])+['mp-brand-card']));grid.append(sec.extract())
  changed=True
 if r['slug']=='freelance-photogrammetry-motion-capture-berlin':
  m['class']=list(dict.fromkeys(m.get('class',[])+['mp-career-detail']))
  scan_route=next(x for x in json.loads((root/'routes.json').read_text()) if x['slug']=='3d-body-scanning')
  scan=BeautifulSoup(json.loads((root/'pages'/scan_route['file']).read_text())['body'],'html.parser').select_one('.mp-hero-visual img')
  picture=m.select_one('.mp-hero-visual img')
  if scan and picture:
   for attr in ['src','width','height']: 
    if scan.get(attr):picture[attr]=scan[attr]
   picture['alt']='Photogrammetry and 3D scanning studio at Mimic Productions'
  primary=m.select_one('.mp-hero-primary')
  if primary:primary['href']='mailto:careers@mimicproductions.com';primary.string='Apply by email'
  secondary=m.select_one('.mp-hero-secondary')
  if secondary:secondary.string='View role details'
  sec=m.select_one('.mp-prose-section');headings=sec.select('.mp-prose-heading h2') if sec else []
  if len(headings)==4:
   paras=sec.select('.mp-prose-body p');ul=sec.select_one('ul');grid=s.new_tag('div',attrs={'class':'mp-role-sections'});cards=[]
   for h in headings:
    card=s.new_tag('article',attrs={'class':'mp-role-card'});card.append(h.extract());grid.append(card);cards.append(card)
   for para in list(paras):
    if para.find_parent('li'):continue
    text=para.get_text(' ',strip=True)
    index=0 if text.startswith('Mimic Productions is looking') else 1 if text.startswith(('We are particularly','Experience in digital')) else 2 if text.startswith('Previous professional') else 3
    cards[index].append(para.extract())
   if ul:cards[1].select_one('p').insert_after(ul.extract())
   apply=s.new_tag('a',attrs={'href':'mailto:careers@mimicproductions.com','class':'mp-pill mp-role-apply'});apply.string='Apply by email';cards[3].append(apply);sec.clear();sec.append(grid)
  changed=True
 if r['slug']=='contact-mimic-productions':
  m['class']=list(dict.fromkeys(m.get('class',[])+['mp-contact-page']))
  columns=m.select('.mp-contact-layout>.mp-content-inner>.mp-content-copy')
  if len(columns)==2:
   columns[0]['class']=list(dict.fromkeys(columns[0].get('class',[])+['mp-contact-details-panel']))
   columns[1]['class']=list(dict.fromkeys(columns[1].get('class',[])+['mp-contact-form-panel']))
   for para in columns[0].find_all('p',recursive=False):para['class']=list(dict.fromkeys(para.get('class',[])+['mp-contact-detail-card']))
  changed=True
 if changed:d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
(root/'restored-gallery-details-report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print('Restored gallery captions:',len(report))
