from paths import ROOT
from bs4 import BeautifulSoup
import json,copy
root=ROOT/'src/data';r=next(x for x in json.loads((root/'routes.json').read_text()) if x['slug']=='about-mimic-productions');path=root/'pages'/r['file'];d=json.loads(path.read_text());s=BeautifulSoup(d['body'],'html.parser')
if s.select_one('main.mp-about'):print('About layout already built.');raise SystemExit
old=s.select_one('main');out=BeautifulSoup('<main class="mp-native-home mp-about"></main>','html.parser');main=out.main
clone=lambda x:copy.copy(x) if x else None
def section(cls):return out.new_tag('section',attrs={'class':cls})
def wrapper():return out.new_tag('div',attrs={'class':'mp-about-inner'})
def blocks(node):return [clone(x) for x in node.select('h1,h2,h3,h4,p')]
def appendall(dest,items):
 for x in items:
  if x:dest.append(x)
scenes=[clone(x) for x in old.select('.mp-scene')];hero=scenes[0];hero['class']=hero.get('class',[])+['mp-about-hero'];main.append(hero)
awardsroot=old.find(id='comp-llbgv6gu');awards=[x for x in awardsroot.select('h2,p') if not x.find_parent(class_='mp-scene')];images=awardsroot.select('img');awardsec=section('mp-about-awards');inner=wrapper();grid=out.new_tag('div',attrs={'class':'mp-about-award-grid'})
for text,img in zip(awards,images):
 item=out.new_tag('article');item.append(clone(img));item.append(clone(text));grid.append(item)
inner.append(grid);awardsec.append(inner);main.append(awardsec)
scenes[1]['class']=scenes[1].get('class',[])+['mp-scene-right']
for h in scenes[1].select('h2'):
 if 'Motion capture' in h.get_text():
  h['class']=h.get('class',[])+['mp-about-caption'];h.find_parent(class_='mp-copy-block')['class'].append('mp-about-caption-block')
for p in scenes[1].select('p'):
 if 'Founded in 2012' in p.get_text():p['class']=p.get('class',[])+['mp-hero-statement']
main.append(scenes[1])
values=old.find(id='comp-llbgv6gw');hs=values.select('h2');ps=values.select('p');sec=section('mp-about-values');inner=wrapper();inner.append(clone(hs[0]));grid=out.new_tag('div',attrs={'class':'mp-about-values-grid'})
for h,p in zip(hs[1:],ps):
 card=out.new_tag('article');card.append(clone(h));card.append(clone(p));grid.append(card)
inner.append(grid);sec.append(inner);main.append(sec);main.append(scenes[2])
founder=old.find(id='comp-llbgv6gy');hs=founder.select('h2');ps=founder.select('p');sec=section('mp-about-founder');inner=wrapper();inner.append(clone(hs[0]));row=out.new_tag('div',attrs={'class':'mp-about-founder-row'});copybox=out.new_tag('div');appendall(copybox,[clone(hs[1]),clone(ps[0])]);portrait=out.new_tag('figure');portrait.append(clone(founder.img));caption=out.new_tag('figcaption');caption.append(clone(hs[2]));portrait.append(caption);row.append(copybox);row.append(portrait);inner.append(row)
row=out.new_tag('div',attrs={'class':'mp-about-founder-row mp-about-founder-history'});gallery=out.new_tag('div',attrs={'class':'mp-about-history-images'})
media=json.loads((root/'about-media.json').read_text())
for m in [x for x in media if x['alt']!='Mimic Productions Founder, David Bennett']:gallery.append(out.new_tag('img',src=m['src'],alt=m['alt'],attrs={'loading':'lazy'}))
row.append(gallery);copybox=out.new_tag('div');appendall(copybox,[clone(x) for x in ps[1:]])
# Restore the founder's original LinkedIn destination.
link=next((a for a in founder.select('a[href]') if 'linkedin.com' in a['href']),None)
if link:copybox.append(clone(link))
row.append(copybox);inner.append(row);sec.append(inner);main.append(sec)
team=old.find(id='comp-llbgv6gz');sec=section('mp-scene mp-about-team');media=out.new_tag('div',attrs={'class':'mp-media'});media.append(clone(team.img));sec.append(media);copybox=out.new_tag('div',attrs={'class':'mp-scene-copy'});appendall(copybox,blocks(team));sec.append(copybox);main.append(sec)
join=old.find(id='comp-llbgv6h0');sec=section('mp-about-join');inner=wrapper();inner.append(clone(join.h2));cols=out.new_tag('div',attrs={'class':'mp-about-opportunities'});ps=join.select('p')
for h,p in zip(join.select('h3'),ps):
 col=out.new_tag('div');col.append(clone(h));col.append(clone(p));cols.append(col)
inner.append(cols);sec.append(inner);main.append(sec)
location=old.find(id='comp-llbgv6h01');sec=section('mp-about-location');sec.append(clone(location.img));main.append(sec)
contact=old.find(id='comp-llbgv6h1');sec=section('mp-about-contact');inner=wrapper();inner.append(clone(contact.h2));content=out.new_tag('div');appendall(content,[clone(x) for x in contact.select('p')]);social=out.new_tag('div',attrs={'class':'mp-about-socials'})
for img in contact.select('img'):
 a=img.find_parent('a');social.append(clone(a or img))
content.append(social);inner.append(content);sec.append(inner);main.append(sec)
d['body']=(root/'header.html').read_text()+str(main)+'@@FOOTER@@';d['native']=True;path.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')));print('Rebuilt About sections from the current live-page structure.')
