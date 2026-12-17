from paths import ROOT
from bs4 import BeautifulSoup
import json,copy
root=ROOT/'src/data';catalog=json.loads((root/'project-highlights-media.json').read_text());report=[]
def key(url):return url.split('/media/')[-1].split('/v1/')[0]
for r in json.loads((root/'routes.json').read_text()):
 if not r['slug'].startswith('project/'):continue
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');m=s.select_one('main');old=m.select_one('.mp-project-gallery,.mp-project-slider')
 if not old:continue
 items=copy.deepcopy(catalog.get(r['slug'],[]));seen={key(x.get('poster',x['src'])) for x in items}
 for image in m.select('.mp-case-story>img,.mp-hero-visual img,.mp-project-overview img,.mp-project-gallery img'):
  if key(image.get('src','')) not in seen:items.append({'type':'image','src':image['src'],'alt':image.get('alt','')});seen.add(key(image['src']))
 items=items[:8];slider=s.new_tag('div',attrs={'class':'mp-project-slider','role':'region','aria-roledescription':'carousel','aria-label':'Project Highlights media'});track=s.new_tag('div',attrs={'class':'mp-project-slider-track','tabindex':'0'});thumbs=s.new_tag('div',attrs={'class':'mp-project-slider-thumbnails','aria-label':'Choose project media'})
 for i,item in enumerate(items):
  slide=s.new_tag('figure',attrs={'class':'mp-project-slide','role':'group','aria-label':f'{i+1} of {len(items)}'})
  if item['type']=='video':
   media=s.new_tag('video',attrs={'src':item['src'],'poster':item['poster'],'controls':'','playsinline':'','preload':'none','aria-label':'Project video'});slide.append(media);poster=item['poster']
  else:
   a=s.new_tag('a',attrs={'href':item['src'],'data-project-image':''});media=s.new_tag('img',attrs={'src':item['src'],'alt':item.get('alt') or m.select_one('h1').get_text(' ',strip=True),'loading':'lazy','decoding':'async'});a.append(media);slide.append(a);poster=item['src']
  track.append(slide);button=s.new_tag('button',attrs={'type':'button','data-slide':str(i),'aria-label':f"Show {item['type']} {i+1}"});thumb=s.new_tag('img',attrs={'src':poster,'alt':'','loading':'lazy'});button.append(thumb)
  if item['type']=='video':label=s.new_tag('span');label.string='Video';button.append(label)
  thumbs.append(button)
 controls=s.new_tag('div',attrs={'class':'mp-project-slider-controls'})
 for text,attr in [('Previous','data-slide-prev'),('Next','data-slide-next')]:
  button=s.new_tag('button',attrs={'type':'button',attr:'','class':'mp-pill'});button.string=text;controls.append(button)
 status=s.new_tag('span',attrs={'class':'mp-slide-status','aria-live':'polite'});status.string=f'1 / {len(items)}';controls.insert(1,status);slider.extend([track,controls,thumbs]);old.replace_with(slider);d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')));report.append({'slug':r['slug'],'slides':len(items),'videos':sum(x['type']=='video' for x in items)})
(root/'project-slider-report.json').write_text(json.dumps(report,indent=2));print('Project sliders:',len(report),'minimum slides:',min(x['slides'] for x in report),'with videos:',sum(x['videos']>0 for x in report))
