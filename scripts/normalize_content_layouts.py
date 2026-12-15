"""Replace remaining fixed Wix content geometry with shared flow layouts."""
from paths import ROOT
from bs4 import BeautifulSoup
import json,copy,re
root=ROOT/'src/data'
def clean(node):
 n=copy.copy(node)
 for x in [n,*n.select('*')]:
  for k in list(x.attrs):
   if k not in {'href','src','alt','title','target','rel','colspan','rowspan','controls','poster','aria-label'}:x.attrs.pop(k,None)
 return n
count=0
for route in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/route['file'];d=json.loads(p.read_text())
 if d.get('native'):continue
 s=BeautifulSoup(d['body'],'html.parser');main=s.select_one('main')
 if not main:continue
 touched=False
 candidates=list(main.select('section.wixui-column-strip'))+list(main.select('section.wixui-section'))
 for old in candidates:
  if not old.parent or old.find_parent(class_='mp-content-section'):continue
  if old.select_one('video,.mp-scene,form,iframe,.mp-content-section,.mp-text-inner,.mp-client-logos'):continue
  if not old.select_one('.wixui-rich-text'):continue
  # Keep functional Wix FAQ widgets and all their original question/answer content.
  if old.select_one('[data-hook="faq-root"]'):continue
  sec=s.new_tag('section',id=old.get('id',''),attrs={'class':'mp-content-section'})
  inner=s.new_tag('div',attrs={'class':'mp-content-inner'});sec.append(inner)
  tokens=[]
  for x in old.select('.wixui-rich-text,img,a[href]'):
   if x.find_parent(class_='wixui-rich-text'):continue
   if x.name=='img' and x.find_parent('a'):continue
   if x.name=='a' and x.find_parent('a'):continue
   if x.name=='img' and ('data:image' in x.get('src','') or not x.get('src')):continue
   if x.name=='a' and not x.get_text(strip=True) and not x.select_one('img'):continue
   tokens.append(x)
  # Repeater items remain self-contained cards. Other content keeps document order.
  groups=[];seen=set()
  for x in tokens:
   item=x.find_parent(class_='wixui-repeater__item')
   if item and id(item) not in seen:
    groups.append([z for z in tokens if z==item or item in z.parents]);seen.add(id(item))
   elif not item:groups.append([x])
  cards=s.new_tag('div',attrs={'class':'mp-content-cards'});media=[];copybox=s.new_tag('div',attrs={'class':'mp-content-copy'});inner.append(copybox)
  for group in groups:
   if len(group)>1:
    dest=s.new_tag('article',attrs={'class':'mp-content-card'});cards.append(dest)
   else:dest=copybox
   for x in group:
    if x.name=='img':
     img=clean(x);img['loading']='lazy'
     if dest==copybox:media.append(img)
     else:dest.append(img)
    elif x.name=='a':
     a=clean(x);a['class']=['mp-content-link' if a.select_one('img') else 'mp-pill'];dest.append(a)
    else:
     block=clean(x);block['class']=['mp-flow-copy']
     for empty in block.select('p'):
      if not empty.get_text(strip=True).replace('\u200b','').replace('\xa0',''):empty.decompose()
     # Manual Wix line breaks are replaced by responsive text wrapping.
     for br in block.select('br'):br.replace_with(' ')
     if block.get_text(strip=True):dest.append(block)
  if media:
   gallery=s.new_tag('div',attrs={'class':'mp-content-media'})
   for img in media:gallery.append(img)
   inner.append(gallery)
   if len(media)==1:inner['class'].append('mp-content-split')
   else:gallery['class'].append('mp-content-gallery')
  if cards.contents:inner.append(cards)
  # Flatten all original fixed-height/grid intermediates around the replacement.
  host=old.find_parent('section',class_='wixui-section')
  if host:
   host['class']=host.get('class',[])+['mp-layout-host']
   parent=old.parent
   while parent and parent!=host:
    parent['class']=parent.get('class',[])+['mp-flow-layer'];parent=parent.parent
  old.replace_with(sec);touched=True;count+=1
 if touched:
  d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
print('Normalized content sections:',count)
