from paths import ROOT,SOURCE
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlparse,unquote
import json,re
out=ROOT;routes=json.loads((out/'src/data/routes.json').read_text());slugs={r['slug'] for r in routes};footer=(out/'src/data/footer.html').read_text();fallbacks=[]
for r in routes:
 p=out/'src/data/pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'lxml')
 if not d.get('native'):
  f=s.select_one('footer')
  if f:f.replace_with(BeautifulSoup(footer,'html.parser'))
 for img in s.select('img[src]'):
  src=img['src']
  if re.search(r'/v1/(?:fill|fit)/w_1,h_1,',src):
   base=src.split('/v1/')[0];uri=base.rsplit('/',1)[-1];img['src']=base+'/v1/fit/w_960,h_640,q_85/'+uri
 for a in s.select('a[href]'):
  href=a['href']
  if href.startswith('@@BASE@@/'):
   path=unquote(urlparse(href.replace('@@BASE@@','')).path.strip('/'))
   if path not in slugs and not (out/'public'/path).exists():
    a['href']=href.replace('@@BASE@@','https://www.mimicproductions.com');fallbacks.append({'from':r['slug'],'href':a['href']})
 for x in s.select('iframe,object,embed'):
  href=x.get('src') or x.get('data')
  if href:
   a=s.new_tag('a',href=href,attrs={'class':'mp-embed-link','target':'_blank','rel':'noopener'});a.string=x.get('title') or 'Open media';x.replace_with(a)
  else:x.decompose()
 d['body']=''.join(str(x) for x in s.body.contents);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
(out/'src/data/production-link-fallbacks.json').write_text(json.dumps(fallbacks,indent=2));print('Production destination fallbacks:',len(fallbacks))
