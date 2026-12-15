from paths import ROOT
from bs4 import BeautifulSoup
import json,re,copy
from native_faqs import render_faq
root=ROOT/'src/data';changed=0;videos=0;plain=0
layout_props={'position','left','right','top','bottom','width','height','min-width','min-height','max-width','max-height','margin','margin-top','margin-bottom','margin-left','margin-right','padding','padding-top','padding-bottom','padding-left','padding-right','grid-area','font-size','line-height','font-family','font-weight','letter-spacing','text-align'}
def content(block):
 b=BeautifulSoup(str(block),'html.parser')
 for x in b.select('*'):
  if x.has_attr('style'):
   styles=[]
   for rule in x['style'].split(';'):
    if ':' in rule:
     key,value=rule.split(':',1)
     if key.strip().lower() not in layout_props:styles.append(key+':'+value)
   if styles:x['style']=';'.join(styles)
   else:del x['style']
  x.attrs.pop('data-mesh-id',None)
  if x.name=='div':x['class']=['mp-copy-block']
 for p in b.select('p'):
  if not p.get_text(strip=True).replace('\u200b','').replace('\xa0',''):p.decompose()
 return b
for r in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'lxml');main=s.select_one('main')
 if not main:continue
 touched=False
 if not d.get('native') and not r['slug'].startswith(('services/','project/')):
  for v in list(main.select('video[src]')):
   strip=v.find_parent('section',class_='wixui-column-strip') or v.find_parent('section')
   if not strip or 'mp-video-section' in strip.get('class',[]):continue
   host=strip.find_parent('section',class_='wixui-section')
   if host:
    host['class']=host.get('class',[])+['mp-video-host']
    parent=strip.parent
    while parent and parent!=host:
     parent['class']=parent.get('class',[])+['mp-flow-layer'];parent=parent.parent
   scene=s.new_tag('section',id=strip.get('id',''),attrs={'class':'mp-scene mp-video-section mp-legacy-scene'})
   media=s.new_tag('div',attrs={'class':'mp-media'});video=copy.copy(v);video.attrs.pop('id',None);video['muted']='';video['playsinline']='';video['loop']='';video['preload']='none';video.attrs.pop('autoplay',None);media.append(video);scene.append(media)
   text=s.new_tag('div',attrs={'class':'mp-scene-copy'})
   blocks=strip.select('.wixui-rich-text')
   for i,b in enumerate(blocks):
    cleaned=content(b)
    if i==0 and not cleaned.select_one('h1,h2,h3'):
     first=cleaned.select_one('p')
     if first and len(first.get_text(strip=True))<180:first['class']=['mp-hero-statement']
    for n in list(cleaned.contents):text.append(n)
   
   for a in strip.select('a[href]'):
    if a.find_parent(class_='wixui-rich-text') or not a.get_text(' ',strip=True):continue
    button=s.new_tag('a',href=a['href'],attrs={'class':'mp-pill'});button.string=re.sub(r'^\s*[-–—]+\s*','',a.get_text(' ',strip=True));text.append(button)
   scene.append(text);strip.replace_with(scene);videos+=1;touched=True
  for section in list(main.select('section.wixui-section')):
   if section.find_parent('section',class_='wixui-section') or 'mp-video-host' in section.get('class',[]):continue
   if section.select_one('img,video,form,iframe,.wixui-repeater,.pro-gallery'):continue
   blocks=section.select('.wixui-rich-text')
   if not blocks:continue
   bg=next((copy.copy(x) for x in section.find_all(recursive=False) if x.get('data-hook')=='bgLayers'),None)
   buttons=[copy.copy(a) for a in section.select('a[href]') if not a.find_parent(class_='wixui-rich-text')]
   faq=section.select_one('[data-hook="faq-root"]');native_faq=render_faq(faq) if faq else None
   section.clear();section['class']=section.get('class',[])+['mp-text-section'];inner=s.new_tag('div',attrs={'class':'mp-text-inner'})
   if bg:section.append(bg)
   for b in blocks:
    for n in list(content(b).contents):inner.append(n)
   for a in buttons:
    a['class']=['mp-pill'];inner.append(a)
   
   if native_faq:inner.append(native_faq)
   section.append(inner);plain+=1;touched=True
 if r['slug']=='blog' or r['slug'].startswith('blog/categories/'):
  main['class']=main.get('class',[])+['mp-blog-index'];h1=main.select_one('h1');nav=main.select_one('.mp-categories')
  if h1 and not main.select_one('.mp-journal-hero'):
   hero=s.new_tag('header',attrs={'class':'mp-journal-hero'});left=s.new_tag('div');k=s.new_tag('p',attrs={'class':'mp-journal-kicker'});k.string='MIMIC PRODUCTIONS JOURNAL';left.append(k);left.append(h1.extract());hero.append(left)
   head=BeautifulSoup(d['head'],'html.parser');meta=head.select_one('meta[name="description"]');intro=s.new_tag('div',attrs={'class':'mp-journal-intro'})
   if meta:
    lead=s.new_tag('p');lead.string=meta.get('content','');intro.append(lead)
   button=s.new_tag('a',href='#mp-journal-grid',attrs={'class':'mp-pill'});button.string='Browse articles';intro.append(button);hero.append(intro);main.insert(0,hero)
   grid=main.select_one('.mp-blog-grid')
   if grid:
    grid['id']='mp-journal-grid'
    if grid.select_one('article'):grid.select_one('article')['data-featured']=''
  touched=True
 if touched:
  d['body']=''.join(str(x) for x in s.body.contents);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')));changed+=1
print('Refined pages:',changed,'native video sections:',videos,'aligned text sections:',plain)
