from paths import ROOT
from bs4 import BeautifulSoup
import json
root=ROOT/'src/data'
for r in json.loads((root/'routes.json').read_text()):
 if not r['slug'].startswith('post/'):continue
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');head=s.select_one('.mp-article-header');cover=head.select_one('.mp-article-cover') if head else None
 if not head or not cover or 'mp-viewport-hero' in head.get('class',[]):continue
 head['class']=head.get('class',[])+['mp-viewport-hero','mp-editorial-hero'];inner=s.new_tag('div',attrs={'class':'mp-hero-inner'});copybox=s.new_tag('div',attrs={'class':'mp-hero-copy'})
 for x in list(head.find_all(recursive=False)):
  if x==cover:continue
  if x.name!='h1':x['data-hero-secondary']=''
  copybox.append(x.extract())
 cover['class']=cover.get('class',[])+['mp-hero-visual'];inner.append(copybox);inner.append(cover.extract());head.append(inner);d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
