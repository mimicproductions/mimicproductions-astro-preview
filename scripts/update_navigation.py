from paths import ROOT
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import json,html,re
esc=lambda s:html.escape(str(s),quote=True)
data=ROOT/'src/data';groups=json.loads((data/'navigation.json').read_text());old=BeautifulSoup((data/'header.html').read_text(),'html.parser');logo=old.select_one('.mp-brand img')['src']
def href(u):
 p=urlparse(u);return '@@BASE@@'+(p.path or '/') if p.hostname in ['mimicproductions.com','www.mimicproductions.com'] else u
descriptions={'AI Avatars':'Interactive digital humans','Scanning':'Face and full-body capture','Modelling + Texturing':'Characters built in detail','Rigging':'Ready for performance','Motion Capture':'Body and facial performance','Animation':'Bring characters to life','Hair + Clothing':'Hair, cloth and simulation','Realtime':'Characters for realtime engines','Rendering + More':'The final image'}
industries={'VFX':'Film and visual effects','Advertising':'Characters for campaigns','Gaming':'Characters for game worlds','Digital Fashion':'Virtual fashion and garments','Music Videos':'Artists and performances','Influencers':'Digital personalities','Immersive':'Interactive experiences','Holograms':'Characters with stage presence','XR':'Extended reality','Robotics':'Character and human interaction','Medical':'Health and medical applications','Conversational AI':'Digital human conversations','Creatures':'Beyond the human form','Sports & Fitness':'Movement and athletic performance'}
services=groups[0];sectors=groups[1];about=next(g for g in groups if g[0][0]=='ABOUT');company=about[1:]+[['Careers','https://www.mimicproductions.com/careers'],['Freelance opportunities','https://www.mimicproductions.com/freelance-photogrammetry-motion-capture-berlin']]
def menu(label,title,description,items,all_url,all_label,kind,descs={}):
 result='<details class="mp-dropdown mp-mega-'+kind+'"><summary>'+label+'<span class="mp-chevron" aria-hidden="true"></span></summary><div class="mp-mega-panel"><div class="mp-mega-inner"><div class="mp-mega-intro"><p class="mp-menu-eyebrow">MIMIC PRODUCTIONS</p><p class="mp-mega-title">'+title+'</p><p class="mp-mega-description">'+description+'</p><a class="mp-mega-all" href="'+href(all_url)+'">'+all_label+' <span aria-hidden="true">↗</span></a></div><div class="mp-mega-grid">'
 for text,url in items:
  result+='<a class="mp-mega-card" href="'+href(url)+'"><span class="mp-mega-card-title">'+esc(text)+'<span class="mp-menu-arrow" aria-hidden="true">↗</span></span>'
  if text in descs:result+='<span class="mp-mega-card-description">'+esc(descs[text])+'</span>'
  result+='</a>'
 result+='</div><button type="button" class="mp-mega-close" aria-label="Close '+esc(label.lower())+' menu">×</button></div></div></details>'
 return result
header='<header class="mp-header"><a href="@@BASE@@/" class="mp-brand" aria-label="Mimic Productions home"><img src="'+esc(logo)+'" alt="Mimic Productions" width="146" height="45"></a><button class="mp-menu-toggle" aria-expanded="false" aria-controls="mp-nav">Menu <span aria-hidden="true">☰</span></button><nav id="mp-nav" aria-label="Main navigation">'
header+=menu('SERVICES','Character services','From the first scan to the final character.',services[1:],services[0][1],'Explore all services','services',descriptions)
header+=menu('INDUSTRIES','Find your industry','Character production across film, games and beyond.',sectors[1:],sectors[0][1],'Explore all industries','industries',industries)
header+='<a href="@@BASE@@/project">PROJECTS</a><a href="@@BASE@@/mimicverse">MIMICVERSE</a>'
header+=menu('ABOUT','Inside Mimic','Meet our studio, our team and the way we work.',company,about[0][1],'About Mimic','company')
header+='<a href="@@BASE@@/blog">JOURNAL</a><a class="mp-header-contact" href="@@BASE@@/contact-mimic-productions">LET’S TALK <span aria-hidden="true">↗</span></a></nav></header>'
(data/'header.html').write_text(header)
for r in json.loads((data/'routes.json').read_text()):
 p=data/'pages'/r['file'];d=json.loads(p.read_text());d['body']=re.sub(r'<header class="mp-header"[^>]*>.*?</header>',lambda _:header,d['body'],count=1,flags=re.S);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
print('Updated shared mega menu on all routes')
