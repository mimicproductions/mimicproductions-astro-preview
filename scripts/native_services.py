from paths import ROOT,SOURCE
from pathlib import Path
from bs4 import BeautifulSoup
import json,html,re
out=ROOT;routes=json.loads((out/'src/data/routes.json').read_text());header=(out/'src/data/header.html').read_text();footer=(out/'src/data/footer.html').read_text();cards=[]
for r in routes:
 if not r['slug'].startswith('services/'):continue
 p=json.loads((out/'src/data/pages'/r['file']).read_text());s=BeautifulSoup(p['body'],'lxml');h=BeautifulSoup(p['head'],'html.parser');title=s.select_one('main h1');desc=h.select_one('meta[name="description"]');img=h.select_one('meta[property="og:image"]')
 if title:cards.append({'slug':r['slug'],'title':title.get_text(' ',strip=True),'description':desc.get('content','') if desc else '', 'image':img.get('content','') if img else '', 'industry':r['slug'].split('/')[-1]})
(out/'src/data/service-cards.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2))
r=next(r for r in routes if r['slug']=='services-by-industry');path=out/'src/data/pages'/r['file'];p=json.loads(path.read_text());s=BeautifulSoup(p['body'],'lxml');h1=s.select_one('main h1');title=h1.get_text(' ',strip=True) if h1 else 'Digital Character Services for Every Industry'
industries={'gaming':'Gaming','vfx':'Film & VFX','advertising':'Advertising','fashion':'Fashion','sports':'Sports','medical':'Medical','xr':'XR & VR','events':'Events','holograms':'Holograms','influencers':'Influencers','robotics':'Robotics','music-videos':'Music Videos','conversational-ai':'Conversational AI','creatures':'Creatures'}
body=header+'<main class="mp-journal mp-service-directory"><h1>'+html.escape(title)+'</h1><nav class="mp-categories" aria-label="Filter services by industry"><a href="?" data-filter="">All industries</a>'
for key,label in industries.items():body+='<a href="?industry='+key+'" data-filter="'+key+'">'+label+'</a>'
body+='</nav><p id="mp-service-count" aria-live="polite">'+str(len(cards))+' services</p><div class="mp-blog-grid" id="mp-service-cards">'
for c in cards:body+='<article data-industry="'+c['industry']+'"><a href="@@BASE@@/'+c['slug']+'"><img src="'+html.escape(c['image'])+'" alt="" loading="lazy" decoding="async"><div><h2>'+html.escape(c['title'])+'</h2><p>'+html.escape(c['description'])+'</p><span>Explore service →</span></div></a></article>'
body+='</div><nav id="mp-service-pagination" aria-label="Service pages"></nav></main>'+footer;p['body']=body;p['head']=re.sub(r'<link[^>]+href="@@BASE@@/assets/style-[^"]+"[^>]*>','',p['head']);p['native']=True;path.write_text(json.dumps(p,ensure_ascii=False,separators=(',',':')));print('Service directory:',len(cards),'services')
