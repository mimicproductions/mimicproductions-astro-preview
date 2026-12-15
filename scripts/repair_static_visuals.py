from paths import ROOT
from bs4 import BeautifulSoup
import json,re,copy
root=ROOT/'src/data';arrows=('5bfb6f_c2ae26a3c5004bca9ea2b860a535f4ab','5bfb6f_ff73ca63250240b2a3c975834afa9356')
for r in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');main=s.select_one('main')
 if not main:continue
 touched=False
 for img in list(main.select('img')):
  if any(a in img.get('src','') for a in arrows):
   parent=img.parent;img.decompose();touched=True
   if parent and parent.name=='a' and not parent.get_text(strip=True) and not parent.select_one('img,video'):parent.decompose()
 for a in main.select('a'):
  if a.get_text(strip=True):
   for svg in a.select('svg'):svg.decompose();touched=True
 static='/' not in r['slug'] and r['slug'] not in {'','blog','project','about-mimic-productions','contact-mimic-productions','services-by-industry'}
 if static:
  main['class']=list(dict.fromkeys(main.get('class',[])+['mp-static-page']));touched=True
  for layer in list(main.select('[data-hook="bgLayers"]')):
   if not layer.select_one('img,video'):layer.decompose()
  for x in main.select('*'):
   if x.has_attr('dir'):x['dir']='ltr'
   if x.get('id','').startswith('comp-'):
    old=x['id'];new='mp-static-'+old[5:];x['id']=new
    for a in main.select('a[href="#'+old+'"]'):a['href']='#'+new
  h1=main.select_one('h1');scene=main.select_one('.mp-scene')
  if h1 and scene and not h1.find_parent(class_='mp-scene'):
   box=scene.select_one('.mp-scene-copy')
   if box:
    parent=h1.parent;box.insert(0,h1.extract())
    if not parent.get_text(strip=True):parent.decompose()
    for x in box.select('.mp-hero-statement'):x['class']=[c for c in x['class'] if c!='mp-hero-statement']
  if h1 and not scene and not main.select_one('.mp-static-hero'):
   title_parent=h1.parent;hero=s.new_tag('section',attrs={'class':'mp-static-hero mp-viewport-hero'});inner=s.new_tag('div',attrs={'class':'mp-hero-inner'});copybox=s.new_tag('div',attrs={'class':'mp-hero-copy'});copybox.append(h1.extract())
   if not title_parent.get_text(strip=True):title_parent.decompose()
   desc=next((x for x in main.select('p') if len(x.get_text(strip=True))>85 and not x.find_parent(class_='mp-service-faq')),None)
   if desc:
    wrap=s.new_tag('div',attrs={'data-hero-secondary':''});wrap.append(desc.extract());copybox.append(wrap)
   inner.append(copybox);head=BeautifulSoup(d['head'],'html.parser');og=head.select_one('meta[property="og:image"]');images=[x for x in main.select('img') if x.get('src') and not x.find_parent(class_='mp-client-logos')];image=next((x for x in images if 'banner' in x.get('alt','').lower()),images[0] if images else None)
   if image:
    visual=s.new_tag('div',attrs={'class':'mp-hero-visual'});visual.append(image.extract());inner.append(visual)
   elif og and r['slug'] not in {'privacy','terms-of-use'}:
    visual=s.new_tag('div',attrs={'class':'mp-hero-visual'});visual.append(s.new_tag('img',src=og['content'],alt=h1.get_text(' ',strip=True),attrs={'loading':'eager'}));inner.append(visual)
   else:hero['class'].append('mp-hero-text-only')
   hero.append(inner);main.insert(0,hero)
  for node in reversed(main.select('section,.mp-content-media,.mp-copy-block,.mp-flow-copy')):
   if not node.get_text(strip=True).replace('\u200b','') and not node.select_one('img,video,iframe,form,svg'):node.decompose()
 # Every first service/video hero gets a viewport contract.
 if r['slug'].startswith('services/') or static or r['slug'] in {'','about-mimic-productions'}:
  first=main.select_one('.mp-static-hero,.mp-service-hero,.mp-scene')
  if first:
   if static and first.parent is not main or static and next((x for x in main.children if getattr(x,'name',None)),None) is not first:
    first.extract();main.insert(0,first)
   first['class']=list(dict.fromkeys(first.get('class',[])+['mp-viewport-hero']))
   inner=first.select_one('.mp-content-inner,.mp-hero-inner')
   if inner:inner['class']=list(dict.fromkeys(inner.get('class',[])+['mp-hero-inner']))
   box=first.select_one('.mp-content-copy,.mp-scene-copy,.mp-hero-copy')
   if box:
    box['class']=list(dict.fromkeys(box.get('class',[])+['mp-hero-copy']))
    title=box.select_one('h1,.mp-hero-title')
    if not title:
     title=box.select_one('.mp-hero-statement,h2,p')
     if title:title['class']=list(dict.fromkeys(title.get('class',[])+['mp-hero-title']))
    for child in box.find_all(recursive=False):
     if child is title or title and title in child.descendants:child.attrs.pop('data-hero-secondary',None)
     else:child['data-hero-secondary']=''
   visual=first.select_one('.mp-content-media,.mp-media,.mp-hero-visual')
   if visual:visual['class']=list(dict.fromkeys(visual.get('class',[])+['mp-hero-visual']))
   touched=True
 if touched:d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
print('Removed decorative arrow rasters and repaired static-page heroes and backgrounds.')
