from paths import ROOT,SOURCE
from pathlib import Path
from bs4 import BeautifulSoup,Comment
from urllib.parse import urlparse,unquote
import json,hashlib,re
out=ROOT;assets=out/'public/assets';routes=[];baseline=[]
source=BeautifulSoup((SOURCE/'home.html').read_text(),'lxml')
nav=source.select_one('nav[aria-label="Site"]')
nav_groups=[]
for li in nav.select('ul')[0].find_all('li',recursive=False):
 links=li.select('a[href]')
 if links:nav_groups.append([(a.get_text(' ',strip=True),a['href']) for a in links])
def local(u):
 p=urlparse(u)
 return '@@BASE@@'+(p.path or '/')+('?' + p.query if p.query else '')+('#'+p.fragment if p.fragment else '') if p.hostname in ['www.mimicproductions.com','mimicproductions.com'] or u.startswith('/') and not u.startswith('//') else u
logo=source.select_one('header img')['src']
header='<header class="mp-header"><a href="@@BASE@@/" class="mp-brand" aria-label="Mimic Productions home"><img src="'+logo+'" alt="Mimic Productions" width="146" height="45"></a><button class="mp-menu-toggle" aria-expanded="false" aria-controls="mp-nav">Menu</button><nav id="mp-nav" aria-label="Main navigation">'
for group in nav_groups:
 label,url=group[0]
 if label in ['Careers','Freelance Photogrammetry & Mocap']:continue
 if len(group)>1:
  header+='<details class="mp-dropdown"><summary>'+label+'</summary><div><a href="'+local(url)+'">'+label+'</a>'+''.join('<a href="'+local(u)+'">'+t+'</a>' for t,u in group[1:])+'</div></details>'
 else:header+='<a href="'+local(url)+'">'+label+'</a>'
header+='<a href="@@BASE@@/blog">BLOG</a></nav></header>'
(out/'src/data/navigation.json').write_text(json.dumps(nav_groups,indent=2))
urls=json.loads((SOURCE/'urls.json').read_text())
if (SOURCE/'pages/services-by-industry.html').exists():urls.append('https://www.mimicproductions.com/services-by-industry')
if 'https://www.mimicproductions.com' not in urls and 'https://www.mimicproductions.com/' not in urls:urls.insert(0,'https://www.mimicproductions.com/')
for i,u in enumerate(urls):
 slug=urlparse(u).path.strip('/');f=(SOURCE/'pages')/((slug or 'index')+'.html')
 if not f.exists():
  if not slug:f=(SOURCE/'home.html')
  else:continue
 s=BeautifulSoup(f.read_text(),'lxml')
 slug=unquote(slug)
 if not s.head or not s.body:continue
 meta={'slug':slug,'url':u,'title':s.title.get_text() if s.title else '', 'description':[x.get('content') for x in s.select('meta[name="description"]')], 'canonical':[x.get('href') for x in s.select('link[rel="canonical"]')], 'headings':[(x.name,x.get_text(' ',strip=True)) for x in s.select('h1,h2,h3')], 'social':[(x.get('property') or x.get('name'),x.get('content')) for x in s.select('meta[property^="og:"],meta[name^="twitter:"],meta[property^="twitter:"]')], 'jsonld':[x.get_text() for x in s.select('script[type="application/ld+json"]')]};baseline.append(meta)
 # Apply the live site's content enhancements at build time, without its runtime.
 for x in s.select('#comp-mty3sxxv,#comp-mty3sxy1,#comp-mty3sxyd,#comp-mty3sxys9,#comp-mty3sy0h1,#comp-mty3sy0m7,#comp-mty3sy0s4,#comp-mty3sy121,#comp-mty3sy1c'):
  x['class']=x.get('class',[])+['mp-s']
 if slug.startswith('services/'):
  def meta(name):
   x=s.select_one('meta[name="'+name+'"],meta[property="'+name+'"]');return x.get('content','') if x else ''
  heading=s.select_one('#comp-mty3sxxz2');src=meta('mp-intro-image')
  if heading and src:
   img=s.new_tag('img',id='mp-intro-image',src=src,alt=meta('mp-intro-alt'),loading='lazy',decoding='async');heading.insert_after(img)
  for id,key in [('comp-mty3sxwj1','og:image:alt'),('comp-mty3sxyw6','mp-capability-alt'),('comp-mty3sy0l','mp-process-alt')]:
   img=s.select_one('#bgMedia_'+id+' img')
   if img and meta(key):img['alt']=meta(key)
 for x in s.select('script'):
  if x.get('type')!='application/ld+json':x.decompose()
 for x in s.find_all(string=lambda t:isinstance(t,Comment)):x.extract()
 for x in s.select('link'):
  if any(v in x.get('rel',[]) for v in ['preload','prefetch','modulepreload','preconnect','dns-prefetch']):x.decompose()
 for x in s.select('meta[name="robots"],meta[name="googlebot"],meta[name="generator"],meta[name="viewport"]'):x.decompose()
 s.head.append(s.new_tag('meta',attrs={'name':'robots','content':'noindex, nofollow'}));s.head.append(s.new_tag('meta',attrs={'name':'viewport','content':'width=device-width, initial-scale=1'}))
 for x in s.select('*'):
  for a in list(x.attrs):
   if a.startswith('on'):del x[a]
 for el in s.select('[data-image-info]'):
  try:
   d=json.loads(el['data-image-info']).get('imageData',{});img=el.select_one('img');uri=d.get('uri')
   if img and uri:
    width=min(int(d.get('width') or 1600),1920);img['src']=uri if uri.startswith(('https://','http://')) else 'https://static.wixstatic.com/media/'+uri+'/v1/fit/w_'+str(width)+',h_1920,q_85/'+uri;img['loading']='lazy';img['decoding']='async';img.attrs.pop('srcset',None)
  except (ValueError,TypeError):pass
 for el in s.select('wix-video[data-video-info]'):
  try:
   info=json.loads(el['data-video-info']);video=el.select_one('video');qs=info.get('qualities',[])
   if video and qs:
    q=next((q for q in qs if q['quality']=='720p'),qs[-1]);video['src']='https://video.wixstatic.com/'+q['url'];video['autoplay']='';video['muted']='';video['playsinline']='';video['loop']='';video['preload']='none';video['style']='width:100%;height:100%;object-fit:cover;opacity:1'
    poster=el.select_one('img')
    if poster:video['poster']=poster['src']
    wrap=el.select_one('wow-image')
    if wrap:wrap['style']='display:none'
  except (ValueError,TypeError):pass
 # Mark background strips for intrinsic mobile layout.
 for strip in s.select('main .wixui-column-strip'):
  bg=s.find(id='bgMedia_'+strip.get('id',''))
  if bg and bg.select_one('img,video'):strip['class']=strip.get('class',[])+['mp-bg']
 # Replace platform navigation with accessible native controls, retaining every destination.
 old=s.select_one('#SITE_HEADER')
 if old:old.replace_with(BeautifulSoup(header,'html.parser'))
 for x in s.select('#pinnedTopRight,nav[aria-label="Page"],#WIX_ADS,#WIX_ADS_BANNER,iframe[src*="recaptcha"],.grecaptcha-badge'):
  x.decompose()
 # Preview sends no enquiries. Keep the existing production form reachable explicitly.
 for form in s.select('form'):
  for x in form.select('button[type="submit"],input[type="submit"]'):x.decompose()
  for x in form.select('input,textarea,select,button'):x['disabled']=''
  notice=s.new_tag('p',attrs={'class':'mp-form-notice'});notice.string='To send your enquiry, open our contact form.'
  a=s.new_tag('a',href='https://www.mimicproductions.com/contact-mimic-productions',attrs={'class':'mp-contact-link'});a.string='Open contact form';notice.append(a);form.append(notice);form['data-preview-form']='true'
 for a in s.select('a[href]'):
  if 'mp-contact-link' not in a.get('class',[]):a['href']=local(a['href'])
  if a['href'].lower().startswith('javascript:'):a['href']='#'
 for x in s.select('style'):
  css=x.get_text();digest=hashlib.sha256(css.encode()).hexdigest()[:18];name=f'style-{digest}.css';(assets/name).write_text(css);x.replace_with(s.new_tag('link',rel='stylesheet',href='@@BASE@@/assets/'+name))
 # Remove animation initial states; content must be visible without Wix hydration.
 for x in s.select('[data-motion-enter], [data-motion-part]'):
  style=x.get('style','')
  if 'opacity: 0' in style:x['style']=style.replace('opacity: 0','opacity: 1')
 page={'slug':slug,'lang':s.html.get('lang','en'),'head':''.join(str(x) for x in s.head.contents),'body':''.join(str(x) for x in s.body.contents)}
 name=hashlib.sha256(slug.encode()).hexdigest()[:16]+'.json';(out/'src/data/pages'/name).write_text(json.dumps(page,ensure_ascii=False,separators=(',',':')));routes.append({'slug':slug,'file':name})
(out/'src/data/routes.json').write_text(json.dumps(routes,indent=2));(out/'src/data/seo-baseline.json').write_text(json.dumps(baseline,ensure_ascii=False,indent=2));print('Converted',len(routes),'routes;',len(list(assets.glob('style-*.css'))),'deduplicated stylesheets',flush=True)
