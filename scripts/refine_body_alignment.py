from paths import ROOT
from bs4 import BeautifulSoup
from collections import Counter
import json,re
root=ROOT/'src/data';report=[]
for route in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/route['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');main=s.select_one('main')
 if not main or 'mp-static-page' not in main.get('class',[]):continue
 before=Counter(re.findall(r'\w+',main.get_text(' ',strip=True)))
 # Body videos are content pairs, not viewport-size background stages.
 for scene in main.select('.mp-scene:not(.mp-viewport-hero)'):
  media=scene.select_one('.mp-media');copy=scene.select_one('.mp-scene-copy')
  if not media or not copy:continue
  scene['class']=['mp-content-section','mp-video-content'];inner=s.new_tag('div',attrs={'class':'mp-content-inner mp-content-split'})
  copy['class']=['mp-content-copy'];media['class']=['mp-content-media','mp-video-panel']
  inner.append(copy.extract());inner.append(media.extract());scene.clear();scene.append(inner)
  for v in media.select('video'):
   v['controls']='';v['preload']='none';v.attrs.pop('autoplay',None);v.attrs.pop('loop',None);v.attrs.pop('style',None)
 # Remove empty source hosts rather than retaining their old canvas height.
 for node in reversed(main.select('section,div')):
  if not node.get_text(strip=True).replace('\u200b','') and not node.select_one('img,video,iframe,form,input,button,svg') and not node.select_one('.mp-viewport-hero'):node.decompose()
 # Text-only sections use a title column and a body column within the logo gutters.
 for section in main.select('.mp-text-section'):
  inner=section.select_one('.mp-text-inner')
  if not inner:continue
  if inner.select_one('.mp-prose-body'):
   body=inner.select_one('.mp-prose-body')
   if 'mp-prose-wide' in inner.get('class',[]) and len(body.select('p'))>=2 and len(body.get_text())>300:body['class']=list(dict.fromkeys(body.get('class',[])+['mp-prose-columns']))
   continue
  section['class']=list(dict.fromkeys(section.get('class',[])+['mp-prose-section']))
  title=s.new_tag('div',attrs={'class':'mp-prose-heading'});body=s.new_tag('div',attrs={'class':'mp-prose-body'})
  for h in list(inner.select('h1,h2,h3')):title.append(h.extract())
  for child in list(inner.children):body.append(child.extract())
  for node in list(body.select('div')):
   if not node.get_text(strip=True) and not node.select_one('img,video,form'):node.decompose()
  if title.get_text(strip=True):inner.append(title);inner.append(body)
  else:
   inner.append(body);inner['class'].append('mp-prose-wide')
   if len(body.select('p'))>=2 and len(body.get_text())>300:body['class'].append('mp-prose-columns')
 # Rebuild the body canvas in document order, including orphan gallery media.
 known={'.mp-viewport-hero','.mp-content-section','.mp-text-section','.mp-client-logo-section','.mp-service-clients'}
 tokens=[]
 def walk(node):
  if not getattr(node,'name',None):
   if str(node).strip():
    block=s.new_tag('p');block.string=str(node);tokens.append(block)
   return
  classes=node.get('class',[])
  if any(k[1:] in classes for k in known):tokens.append(node);return
  if node.name in {'script','style','source'}:return
  if node.name in {'img','video','iframe','form','h1','h2','h3','h4','h5','h6','p','ul','ol','table','a'} or node.get('data-testid')=='richTextElement':
   if node.get_text(strip=True) or node.name in {'img','video','iframe','form'} or node.select_one('img,video,iframe,form'):tokens.append(node)
   return
  for child in list(node.children):walk(child)
 for child in list(main.children):walk(child)
 rebuilt=[];pending=None
 for token in tokens:
  if any(k[1:] in token.get('class',[]) for k in known):
   pending=None;rebuilt.append(token.extract());continue
  if pending is None:
   section=s.new_tag('section',attrs={'class':'mp-content-section mp-recovered-content'});pending=s.new_tag('div',attrs={'class':'mp-content-inner mp-recovered-grid'});section.append(pending);rebuilt.append(section)
  pending.append(token.extract())
 main.clear()
 for node in rebuilt:main.append(node)
 main['class']=list(dict.fromkeys(main.get('class',[])+['mp-clean-static']))
 # Old canvas selectors and inline dimensions must not govern native body sections.
 for node in main.select('*'):
  if node.find_parent(class_='mp-viewport-hero') or 'mp-viewport-hero' in node.get('class',[]):continue
  if node.has_attr('class'):node['class']=[c for c in node['class'] if c.startswith('mp-')]
  node.attrs.pop('style',None)
 after=Counter(re.findall(r'\w+',main.get_text(' ',strip=True)))
 if before!=after:raise RuntimeError('Content changed: '+route['slug'])
 d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')));report.append(route['slug'])
print('Rebuilt body alignment on',len(report),'static pages, preserving all words.')
