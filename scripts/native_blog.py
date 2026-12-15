from paths import ROOT,SOURCE
from pathlib import Path
from bs4 import BeautifulSoup
import json,re,html
out=ROOT;routes=json.loads((out/'src/data/routes.json').read_text());header=(out/'src/data/header.html').read_text();footer=(out/'src/data/footer.html').read_text();cards=[]
def esc(s):return html.escape(str(s),quote=True)
def native_head(h):return re.sub(r'<link[^>]+href="@@BASE@@/assets/style-[^"]+"[^>]*>','',h)
for r in routes:
 if not r['slug'].startswith('post/'):continue
 path=out/'src/data/pages'/r['file'];page=json.loads(path.read_text());s=BeautifulSoup(page['body'],'lxml');article=s.select_one('[data-hook="post-description"]');title=s.select_one('h1')
 if not article or not title:print('Missing article',r['slug']);continue
 ld={}
 for x in BeautifulSoup(page['head'],'html.parser').select('script[type="application/ld+json"]'):
  try:
   d=json.loads(x.text)
   if d.get('@type')=='BlogPosting':ld=d
  except:pass
 for x in article.select('script,style,button,svg'):x.decompose()
 for x in article.select('iframe'):
  a=s.new_tag('a',href=x.get('src',''),attrs={'target':'_blank','rel':'noopener'});a.string=x.get('title','Watch video');x.replace_with(a)
 for x in article.select('*'):
  for a in list(x.attrs):
   if a not in ['href','src','alt','title','target','rel','colspan','rowspan','width','height','start','id']:del x[a]
  if x.name=='img':x['loading']='lazy';x['decoding']='async';x.attrs.pop('width',None);x.attrs.pop('height',None)
 # Empty Ricos nodes occupy no space in a static article.
 for p in article.select('p'):
  if not p.get_text(strip=True) and not p.select_one('img,video'):p.decompose()
 cats=[]
 for a in s.select('a[href*="/blog/categories/"]'):
  if a.get_text(' ',strip=True) and (a.get_text(' ',strip=True),a['href']) not in cats:cats.append((a.get_text(' ',strip=True),a['href']))
 date=ld.get('datePublished','')[:10];name=title.get_text(' ',strip=True);im=ld.get('image',{});im=im.get('url','') if isinstance(im,dict) else im
 cards.append({'slug':r['slug'],'title':name,'date':date,'description':ld.get('description',''),'image':im,'categories':cats})
 page['body']=header+'<main class="mp-article"><nav aria-label="Breadcrumb"><a href="@@BASE@@/">Home</a> / <a href="@@BASE@@/blog">Blog</a></nav><article><header><h1>'+esc(name)+'</h1><p class="mp-article-meta">'+('<time datetime="'+date+'">'+date+'</time> · ' if date else '')+'Mimic Productions</p></header><div class="mp-prose">'+str(article)+'</div><nav class="mp-categories" aria-label="Article categories">'+''.join('<a href="'+esc(u)+'">'+esc(t)+'</a>' for t,u in cats)+'</nav></article><a class="mp-pill" href="@@BASE@@/blog">All articles</a></main>'+footer;page['head']=native_head(page['head']);page['native']=True;path.write_text(json.dumps(page,ensure_ascii=False,separators=(',',':')))
cards.sort(key=lambda c:c['date'],reverse=True);(out/'src/data/blog-cards.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2))
# Restore the live article recommendation section as native links.
for r in routes:
 if not r['slug'].startswith('post/'):continue
 path=out/'src/data/pages'/r['file'];p=json.loads(path.read_text())
 related='<section class="mp-related"><h2>Recent Posts</h2><div>'
 for c in [c for c in cards if c['slug']!=r['slug']][:3]:related+='<a href="@@BASE@@/'+c['slug']+'"><img src="'+esc(c['image'])+'" alt="" loading="lazy"><p>'+esc(c['title'])+'</p></a>'
 related+='</div></section>';p['body']=p['body'].replace('</main>',related+'</main>');path.write_text(json.dumps(p,ensure_ascii=False,separators=(',',':')))
for r in routes:
 if r['slug']!='blog' and not r['slug'].startswith('blog/categories/'):continue
 path=out/'src/data/pages'/r['file'];p=json.loads(path.read_text());s=BeautifulSoup(p['body'],'lxml');h=s.select_one('main h1');title=h.get_text(' ',strip=True) if h else ('Blog & Insights' if r['slug']=='blog' else r['slug'].split('/')[-1].replace('-',' ').title());subset=cards
 aliases={}
 raw=BeautifulSoup((SOURCE/'pages'/(r['slug']+'.html')).read_text(),'lxml')
 for h in raw.select('main h2'):
  a=h.find_parent('a',href=True)
  if a:aliases[a['href'].split('mimicproductions.com/')[-1].strip('/')]=h.get_text(' ',strip=True)
 if r['slug']!='blog':subset=[c for c in cards if c['slug'] in aliases or any(u.rstrip('/').endswith('/'+r['slug']) for t,u in c['categories'])]
 body=header+'<main class="mp-journal"><h1>'+esc(title)+'</h1><nav class="mp-categories" aria-label="Blog categories"><a href="@@BASE@@/blog">All posts</a>'
 cat_routes=[x for x in routes if x['slug'].startswith('blog/categories/')]
 body+=''.join('<a href="@@BASE@@/'+x['slug']+'">'+esc(x['slug'].split('/')[-1].replace('-',' ').title())+'</a>' for x in cat_routes)+'</nav><div class="mp-blog-grid">'
 for c in subset:
  body+='<article><a href="@@BASE@@/'+c['slug']+'">'+('<img src="'+esc(c['image'])+'" alt="" loading="lazy" decoding="async">' if c['image'] else '')+'<div><time datetime="'+c['date']+'">'+c['date']+'</time><h2>'+esc(aliases.get(c['slug'],c['title']))+'</h2><p>'+esc(c['description'])+'</p><span>Read article →</span></div></a></article>'
 body+='</div></main>'+footer;p['body']=body;p['head']=native_head(p['head']);p['native']=True;path.write_text(json.dumps(p,ensure_ascii=False,separators=(',',':')))
print('Native blog:',len(cards),'articles')
