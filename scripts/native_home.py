from paths import ROOT,SOURCE
from bs4 import BeautifulSoup
from pathlib import Path
import json,html,re
out=ROOT
routes=json.loads((out/'src/data/routes.json').read_text());route=next(r for r in routes if not r['slug']);path=out/'src/data/pages'/route['file'];page=json.loads(path.read_text());s=BeautifulSoup(page['body'],'lxml')
raw=BeautifulSoup((SOURCE/'home.html').read_text(),'lxml')
def rich(id):
 x=s.select_one('#'+id)
 return ''.join(str(t) for t in x.select('.wixui-rich-text'))
def clean(content):
 b=BeautifulSoup(content,'html.parser')
 for x in b.select('*'):
  for attr in list(x.attrs):
   if attr not in ['href','alt','src','title','target','rel']:del x[attr]
 return str(b)
def image(x):
 img=x.select_one('img')
 if not img:return ''
 return '<img src="'+html.escape(img['src'])+'" alt="'+html.escape(img.get('alt',''))+'" loading="lazy" decoding="async">'
def media(id):
 x=s.select_one('#'+id);v=x.select_one('video[src]')
 if v:
  return '<div class="mp-media"><video src="'+html.escape(v['src'])+'" poster="'+html.escape(v.get('poster',''))+'" muted loop playsinline preload="none" aria-label="'+html.escape(x.get_text(' ',strip=True)[-150:])+'"></video></div>'
 return '<div class="mp-media">'+image(x)+'</div>'
def scene(id,side='left'):
 return '<section class="mp-scene mp-scene-'+side+'">'+media(id)+'<div class="mp-scene-copy">'+clean(rich(id))+'</div></section>'
main='<main id="mp-main" class="mp-native-home">'
main+=scene('comp-kf7a5jd5')+scene('comp-kf7abcy4','right')
main+='<section class="mp-intro">'+clean(rich('comp-lxtfvx6n'))+'</section>'
labels=['3D FASHION','SOCIAL MEDIA','AR / VR / XR','VISUAL ARTS','FILM & TV','CONVERSATIONAL AI','SPORTS & FITNESS','MUSIC VIDEOS & PERFORMANCES','VIDEO GAMES','ADVERTISING','ROBOTICS','HOLOGRAMS']
links=['digital-fashion','influencers','xr','vfx','vfx','conversationalai','3d-sports-fitness','music-videos','gaming','advertising-agencies','robotics','holograms']
imgs=s.select_one('#comp-llbgv671').select('img')
main+='<section class="mp-industry-grid" aria-label="Industries">'
for label,link,img in zip(labels,links,imgs):main+='<a href="@@BASE@@/'+link+'"><img src="'+html.escape(img['src'])+'" alt="" loading="lazy" decoding="async"><span>'+label+'</span></a>'
main+='</section><section class="mp-intro mp-collaborators">'+clean(rich('comp-m0ld423g'))+'</section>'
main+='<section class="mp-split"><div>'+clean(rich('comp-mfuwbr96'))+'<a class="mp-pill" href="https://www.mimicminds.com/">Explore Mimic Minds</a></div>'+image(s.select_one('#comp-mfuwbr96'))+'</section>'
main+=scene('comp-kf7aztwk','right')
services=s.select_one('#comp-kf7b0y4g');blocks=services.select('.wixui-rich-text');anchors=services.select('a[href]');main+='<section class="mp-services"><div>'+clean(str(blocks[0]))+'</div><div class="mp-service-grid">'
for idx in range(1,len(blocks),2):
 title=blocks[idx];desc=blocks[idx+1] if idx+1<len(blocks) else None
 link=anchors[(idx-1)//2]['href'] if (idx-1)//2<len(anchors) else '@@BASE@@/3d-character-services'
 main+='<a href="'+link+'">'+clean(str(title))+(clean(str(desc)) if desc else '')+'<span aria-hidden="true">→</span></a>'
main+='</div></section>'
for id,side in [('comp-kf7b5bxu','left'),('comp-kf7b7jjy','right'),('comp-kf7ba5aq','left')]:main+=scene(id,side)
main+='<section class="mp-studio">'+clean(rich('comp-lyiau7o3'))+image(s.select_one('#comp-mfuxr4gb'))+clean(rich('comp-mfuxtg1q'))+'<a class="mp-pill" href="https://www.mimicminds.com/mimic-ai-studio">Explore Mimic Studio</a></section>'
main+='<section class="mp-featured">'+clean(rich('comp-lugk3g4y'))+'<div>'
for a in s.select_one('#comp-lugk3a49').select('a[href]'):
 if a.select_one('img'):main+='<a href="'+a['href']+'">'+image(a)+'</a>'
main+='</div></section>'+scene('comp-kf7c6gv3')+scene('comp-kf7c7254','right')
main+='<section class="mp-enquiry"><div><h2>CONTACT US</h2></div><div>'+clean(''.join(str(x) for x in s.select_one('form').select('.wixui-rich-text'))) +'<a class="mp-pill" href="https://www.mimicproductions.com/contact-mimic-productions">Open contact form</a><p class="mp-preview-note">Enquiries are handled through our existing contact form.</p></div></section></main>'
header=str(s.select_one('.mp-header'));footer=s.select_one('footer')
# Source footer content is retained as native semantic groups.
f='<footer class="mp-footer">'
def foot(id):
 x=footer.select_one('#'+id);return clean(str(x)) if x else ''
def links(labels):
 result=''
 for label in labels:
  a=next((a for a in footer.select('a[href]') if a.get_text(' ',strip=True)==label),None)
  if a:result+=clean(str(a))
 return '<nav>'+result+'</nav>'
f+='<div>'+foot('comp-ipzi1lzj')+foot('comp-iq0ztr2f')+'</div>'
f+='<div>'+foot('comp-ipzh12nc')+links(['Character Services','Motion Capture','Scanning','Industries'])+'</div>'
f+='<div>'+foot('comp-ipzh72wc')+links(['About','Contact us','Terms of Use','Blog','Services','Projects','NEWSLETTER'])+'</div>'
f+='<div>'+foot('comp-ipzhdlf1')+foot('comp-iqplcfc4')+foot('comp-iqplfly6')+foot('comp-j5jeuan2')+'</div>'
f+='<div>'+foot('comp-iqplp5du')+'<nav>'
for a in footer.select('a[href]'):
 u=a['href'];label=next((label for key,label in [('facebook.com','Facebook'),('vimeo.com','Vimeo'),('youtube.com','YouTube'),('linkedin.com/company','LinkedIn'),('instagram.com','Instagram'),('twitter.com','X')] if key in u),None)
 if label:f+='<a href="'+html.escape(u)+'" rel="noopener">'+label+'</a>'
f+='</nav></div><div class="mp-footer-network">'+foot('comp-mli1647p')
for a in footer.select('a[href]'):
 if a.select_one('img') and not any(k in a['href'] for k in ['facebook','vimeo','youtube','linkedin','instagram','twitter']):f+='<a href="'+a['href']+'">'+image(a)+'</a>'
f+='</div><div class="mp-footer-legal">'+foot('hyipt6ka')+foot('hyhesuf7')+'</div></footer>'
page['body']=header+main+f;page['native']=True
page['head']=re.sub(r'<link[^>]+href="@@BASE@@/assets/style-[^"]+"[^>]*>','',page['head'])
path.write_text(json.dumps(page,ensure_ascii=False,separators=(',',':')))
(out/'src/data/footer.html').write_text(f);(out/'src/data/header.html').write_text(header)
print('Native homepage saved')
