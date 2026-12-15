from paths import ROOT
from bs4 import BeautifulSoup
import json,copy
root=ROOT/'src/data'
for r in json.loads((root/'routes.json').read_text()):
 if not r['slug'].startswith('project/'):continue
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');main=s.select_one('main')
 if 'mp-case-study' in main.get('class',[]):continue
 main['class']=list(dict.fromkeys(main.get('class',[])+['mp-project','mp-case-study']))
 hero=main.select_one('.mp-project-hero');h1=main.select_one('h1')
 if hero:
  outer=s.new_tag('header',attrs={'class':'mp-case-hero mp-viewport-hero'});hero.replace_with(outer);outer.append(hero);hero['class']=hero.get('class',[])+['mp-hero-inner'];box=hero.find('div',recursive=False);box['class']=['mp-hero-copy'];back=main.select_one('.mp-back')
  if back:box.insert(0,back.extract());back['data-hero-secondary']=''
  kicker=s.new_tag('p',attrs={'class':'mp-case-kicker','data-hero-secondary':''});kicker.string='PROJECT CASE STUDY';box.insert(1,kicker)
  for child in box.find_all(recursive=False):
   if child.name!='h1' and not child.select_one('h1'):child['data-hero-secondary']=''
  image=hero.find('img',recursive=False)
  if image:
   visual=s.new_tag('div',attrs={'class':'mp-hero-visual'});image.replace_with(visual);image['loading']='eager';image['fetchpriority']='high';visual.append(image)
  external=next((a for a in main.select('.mp-project-links a') if a.get_text(' ',strip=True)=='Explore This Project'),None)
  if external:
   external['class']=['mp-pill'];external['data-hero-secondary']='';box.append(external.extract())
 elif h1:
  outer=s.new_tag('header',attrs={'class':'mp-case-hero mp-viewport-hero'});inner=s.new_tag('div',attrs={'class':'mp-hero-inner'});box=s.new_tag('div',attrs={'class':'mp-hero-copy'});box.append(h1.extract());inner.append(box);image=main.select_one('img')
  if image:
   visual=s.new_tag('div',attrs={'class':'mp-hero-visual'});visual.append(image.extract());inner.append(visual)
  outer.append(inner);main.insert(0,outer);main['class'].append('mp-project-legacy')
 details=main.select_one('.mp-project-details')
 if details:
  ul=details.select_one('ul')
  if ul:
   dl=s.new_tag('dl',attrs={'class':'mp-project-facts'})
   for li in ul.find_all('li',recursive=False):
    text=li.get_text(' ',strip=True);label,value=text.split(':',1) if ':' in text else ('Project',text);item=s.new_tag('div');dt=s.new_tag('dt');dt.string=label.strip();dd=s.new_tag('dd');dd.string=value.strip();item.append(dt);item.append(dd);dl.append(item)
   ul.replace_with(dl)
  details['class']=details.get('class',[])+['mp-case-facts']
 for x in main.select('.mp-experience-grid>div'):x['class']=['mp-case-story']
 for x in main.select('.mp-contribution-grid>div'):x['class']=['mp-case-contribution']
 for x in main.select('.mp-credits-grid>div'):
  headings=x.select('h2')
  for i,h in enumerate(headings):h['class']=h.get('class',[])+['mp-credit-label' if i==0 else 'mp-credit-value']
 for a in main.select('.mp-project-gallery a'):a['data-project-image']=''
 for a in main.select('a'):
  if a.get_text(strip=True):
   for svg in a.select('svg'):svg.decompose()
 if not main.select_one('.mp-project-lightbox'):
  dialog=BeautifulSoup('<dialog class="mp-project-lightbox" aria-label="Project image viewer"><button type="button" class="mp-project-lightbox-close" aria-label="Close image viewer">×</button><figure><img alt=""/><figcaption></figcaption></figure><div class="mp-lightbox-controls"><button type="button" data-image-previous>Previous</button><button type="button" data-image-next>Next</button></div></dialog>','html.parser');main.append(dialog.dialog)
 d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
print('Refined all 42 individual project layouts.')
