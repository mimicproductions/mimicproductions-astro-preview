from paths import ROOT,SOURCE
from bs4 import BeautifulSoup
from pathlib import Path
import json,re,html
from urllib.parse import unquote
out=ROOT;routes=json.loads((out/'src/data/routes.json').read_text());header=(out/'src/data/header.html').read_text();footer=(out/'src/data/footer.html').read_text();cards=[]
def clean(content):
 b=BeautifulSoup(content,'html.parser')
 for x in b.select('*'):
  for attr in list(x.attrs):
   if attr not in ['href','src','alt','title','target','rel','colspan','rowspan']:del x[attr]
  if x.name=='img':x['loading']='lazy';x['decoding']='async'
 return str(b)
for r in routes:
 if not r['slug'].startswith('project/'):continue
 path=out/'src/data/pages'/r['file'];page=json.loads(path.read_text());s=BeautifulSoup(page['body'],'lxml');title=s.select_one('#comp-mff6ujbr')
 if not title:
  h=s.select_one('main h1');im=s.select_one('main img');meta=BeautifulSoup(page['head'],'html.parser').select_one('meta[name=description]')
  if h:cards.append({'slug':r['slug'],'title':h.get_text(' ',strip=True),'description':meta.get('content','') if meta else '', 'image':im['src'] if im else ''})
  continue
 def rich(id):
  x=s.select_one('#'+id);return clean(str(x)) if x else ''
 def image(id):
  x=s.select_one('#'+id+' img');return clean(str(x)) if x else ''
 main='<main class="mp-project"><a class="mp-back" href="@@BASE@@/project">‹ All projects</a><div class="mp-project-hero"><div>'+rich('comp-mff6ujbr')+rich('comp-mff6vie5')+'</div>'+image('comp-mff6h2ty')+'</div><section class="mp-project-overview"><div>'+rich('comp-mfdxkum31')+rich('comp-mfgpxome')+'</div>'+image('comp-mff9espy')+'</section><aside class="mp-project-details">'+rich('comp-mff6dgch')+rich('comp-mff6nkov')+rich('comp-mfghco0h')+'</aside><section>'+rich('comp-mff9i0zf')+'<div class="mp-experience-grid">'
 for imageid,textid in [('comp-mff9mf8x','comp-mff9io4g'),('comp-mff9o2tl','comp-mff9q4cb'),('comp-mff9qrj0','comp-mff9qzs7')]:main+='<div>'+image(imageid)+rich(textid)+'</div>'
 main+='</div></section><section>'+rich('comp-mff9rsok')+'<div class="mp-contribution-grid">'+rich('comp-mffb93st')+rich('comp-mfgn7ksl')+rich('comp-mfgpv724')+'</div></section><section>'+rich('comp-mff9yboi')+'<div class="mp-project-gallery">'
 seen=set()
 for img in s.select('.pro-gallery img[src]'):
  src=img['src']
  if src in seen:continue
  seen.add(src);main+='<a href="'+html.escape(src)+'" target="_blank" rel="noopener">'+clean(str(img))+'</a>'
 main+='</div></section><section>'+rich('comp-mffa0z55')+'<div class="mp-credits-grid">'
 for label,value in [('comp-mfgotuxg','comp-mfgoxvfj'),('comp-mfgp3bdu','comp-mffa81ra'),('comp-mfgoypu5','comp-mfgozytd'),('comp-mfgp0rej','comp-mffa62cw'),('comp-mfgp231e','comp-mffa6ph3')]:main+='<div>'+rich(label)+rich(value)+'</div>'
 main+='</div></section><div class="mp-project-links">'
 for a in s.select('main a[href]'):
  if a.get_text(' ',strip=True) in ['Explore This Project','Work with Us','Book a Call']:main+=clean(str(a))
 main+='</div><section class="mp-project-cta">'+rich('comp-mffaarbw')+rich('comp-mffabw6b')+'</section></main>'
 page['body']=header+main+footer;page['head']=re.sub(r'<link[^>]+href="@@BASE@@/assets/style-[^"]+"[^>]*>','',page['head']);page['native']=True;path.write_text(json.dumps(page,ensure_ascii=False,separators=(',',':')))
 img=s.select_one('#comp-mff6h2ty img');intro=s.select_one('#comp-mff6vie5')
 cards.append({'slug':r['slug'],'title':title.get_text(' ',strip=True),'description':intro.get_text(' ',strip=True) if intro else '', 'image':img['src'] if img else ''})
(out/'src/data/project-cards.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2))
for r in routes:
 if r['slug']!='project':continue
 path=out/'src/data/pages'/r['file'];p=json.loads(path.read_text());s=BeautifulSoup(p['body'],'lxml');headings=s.select('main h1,main h2,main h3');title=s.select_one('main h1');title=title.get_text(' ',strip=True) if title else 'Projects'
 aliases={}
 raw=BeautifulSoup((SOURCE/'pages/project.html').read_text(),'lxml')
 for h in raw.select('main h2'):
  for parent in h.parents:
   a=parent.select_one('a[href*="/project/"]')
   if a:
    aliases[unquote(a['href'].split('mimicproductions.com/')[-1].strip('/'))]=h.get_text(' ',strip=True);break
 body=header+'<main class="mp-journal"><h1>'+html.escape(title)+'</h1><div class="mp-blog-grid">'
 for c in cards:body+='<article><a href="@@BASE@@/'+c['slug']+'"><img src="'+html.escape(c['image'])+'" alt="" loading="lazy"><div><h2>'+html.escape(aliases.get(c['slug'],c['title']))+'</h2><p>'+html.escape(c['description'][:220])+'</p><span>Explore project →</span></div></a></article>'
 p['body']=body+'</div></main>'+footer;p['head']=re.sub(r'<link[^>]+href="@@BASE@@/assets/style-[^"]+"[^>]*>','',p['head']);p['native']=True;path.write_text(json.dumps(p,ensure_ascii=False,separators=(',',':')))
print('Native projects:',len(cards))
