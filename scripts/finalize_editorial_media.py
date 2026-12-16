from paths import ROOT
from bs4 import BeautifulSoup
from copy import copy
import json
root=ROOT/'src/data';dimensions=json.loads((root/'media-dimensions.json').read_text());jobs={}
for route in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/route['file'];d=json.loads(p.read_text())
 if 'mp-editorial-sections' not in d['body']:continue
 s=BeautifulSoup(d['body'],'html.parser');main=s.select_one('main');hero=main.select_one('.mp-cinematic-hero');video=hero.select_one('video') if hero else None
 if route['slug'] in ['3d-hair-and-clothing','body-and-facial-rigging'] and video:
  needle='cloth' if route['slug']=='3d-hair-and-clothing' else 'facial rigging'
  sec=next((x for x in main.select('.mp-story-section') if x.select_one('h2') and needle in x.select_one('h2').get_text(' ',strip=True).lower()),None)
  if sec and not sec.select_one('video'):
   media=sec.select_one('.mp-story-media')
   if media:media.clear()
   else:media=s.new_tag('div',attrs={'class':'mp-story-media'});sec.select_one('.mp-story-inner').append(media);sec['class']=list(dict.fromkeys(sec.get('class',[])+['mp-story-with-media']))
   sec['data-story-variant']='feature';f=s.new_tag('figure',attrs={'class':'mp-story-figure'});v=copy(video)
   for attr in ['autoplay','loop','muted','style','class']:v.attrs.pop(attr,None)
   v['controls']='';v['playsinline']='';v['preload']='none';f.append(v);caption=hero.select('.mp-hero-copy p');cap=s.new_tag('figcaption');cap.string=caption[-1].get_text(' ',strip=True) if caption else 'Production demonstration';f.append(cap);media.append(f)
 for sec in main.select('.mp-story-compact'):
  for media in sec.select('.mp-story-media'):media.decompose()
  sec['class']=[x for x in sec.get('class',[]) if x!='mp-story-with-media']
 for img in main.select('.mp-story-figure img,.mp-project-tile>img'):
  src=img.get('src','');original=img.get('data-original-src','')
  if original in dimensions and max(dimensions[original].values())>=900 and src not in dimensions:
   img['src']=original;img.attrs.pop('data-original-src',None);src=original
  if max(int(img.get('width') or 1600),int(img.get('height') or 1600))<900 and img.find_parent(class_='mp-story-figure') and '/v1/' in src and 'static.wixstatic.com/media/' in src:
   img['data-original-src']=src;img['src']=src.split('/v1/')[0]+'/v1/fit/w_1600,h_1400,q_90/'+src.rsplit('/',1)[-1];src=img['src']
  if src in dimensions:img['width']=str(dimensions[src]['width']);img['height']=str(dimensions[src]['height'])
  if img.has_attr('data-original-src') and src not in dimensions:jobs[src]=img['data-original-src']
 d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
(root/'editorial-media-jobs.json').write_text(json.dumps(jobs,indent=2));print('High-resolution editorial images to verify:',len(jobs))
