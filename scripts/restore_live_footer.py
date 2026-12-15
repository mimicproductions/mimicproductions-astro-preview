from paths import ROOT
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import json,html,re
root=ROOT/'src/data';ref=json.loads((root/'live-footer-reference.json').read_text());s=BeautifulSoup(ref['html'],'html.parser');esc=lambda x:html.escape(str(x),quote=True)
def text(id):
 x=s.select_one('#'+id);return x.get_text(' ',strip=True) if x else ''
def href(u):
 p=urlparse(u or '')
 return '@@BASE@@'+(p.path or '/')+('#'+p.fragment if p.fragment else '') if p.hostname in ['www.mimicproductions.com','mimicproductions.com'] else u
links={a.get_text(' ',strip=True):a for a in s.select('a[href]') if a.get_text(' ',strip=True)}
def link(label,cls=''):
 a=links.get(label)
 return '<a'+(' class="'+cls+'"' if cls else '')+' href="'+esc(href(a['href']))+'">'+esc(label)+'</a>' if a else ''
f='<footer class="mp-live-footer"><div class="mp-live-footer-inner"><div class="mp-live-footer-columns"><div class="mp-live-footer-about"><h2>'+link('ABOUT MIMIC')+'</h2><p>'+esc(text('comp-iq0ztr2f'))+'</p></div><div><h3>'+link('3D SERVICES')+'</h3><nav aria-label="Footer services">'+''.join(link(x) for x in ['Character Services','Motion Capture','Scanning'])+link('Industries','mp-footer-large-link')+'</nav></div><div><h3>'+link('COMPANY')+'</h3><nav aria-label="Footer company">'+''.join(link(x) for x in ['About','Contact us','Terms of Use','Blog'])+link('Services','mp-footer-large-link')+link('Projects','mp-footer-project-link')+'</nav></div><div><h3>'+link('CONTACT US')+'</h3><div class="mp-live-footer-contact">'+link('info@mimicproductions.com')+'<p>'+esc(text('comp-iqplfly6'))+'</p><p class="mp-live-footer-address">'+ '<br>'.join(esc(p.get_text('\n',strip=True)).replace('\n','<br>') for p in s.select('#comp-j5jeuan2 p'))+'</p></div></div><div><h3>'+esc(text('comp-iqplp5du'))+'</h3><div class="mp-live-footer-socials">'
for a in s.select('a[href]'):
 img=a.select_one('img')
 if not img:continue
 if img.get('id','').startswith(('img_0_comp-iiti','img_1_comp-iiti','img_2_comp-iiti','img_0_comp-jjq','img_1_comp-jjq','img_2_comp-jjq')):
  f+='<a href="'+esc(a['href'])+'" aria-label="'+esc(img.get('alt',''))+'" target="_blank" rel="noopener"><img src="'+esc(img['src'])+'" alt="'+esc(img.get('alt',''))+'" width="27" height="27" loading="lazy"></a>'
f+='</div>'+link('NEWSLETTER','mp-live-footer-button')+'<a class="mp-live-footer-button" href="https://www.mimicproductions.com/#comp-mxn3qbe4">Join Our Community</a></div></div><div class="mp-live-footer-network"><h3>'+link('NETWORK PARTNERSHIPS')+'</h3><div class="mp-live-footer-partners">'
for img in s.select('img'):
 if not img.get('id','').startswith('img_comp-'):continue
 node=next((n for n in ref['nodes'] if n.get('id')==img['id'] and n['tag']=='IMG'),None)
 if not node:continue
 a=img.find_parent('a');url=href(a['href']) if a and a.get('href') else '@@BASE@@/about-mimic-productions'
 f+='<a href="'+esc(url)+'"><img src="'+esc(img['src'])+'" alt="'+esc(img.get('alt',''))+'" width="'+str(round(node['rect']['w']))+'" height="'+str(round(node['rect']['h']))+'" loading="lazy"></a>'
f+='</div></div><div class="mp-live-footer-legal"><p class="mp-live-footer-copyright">'+esc(text('hyipt6ka'))+'</p><div>'+''.join('<p>'+esc(p.get_text(' ',strip=True))+'</p>' for p in s.select('#hyhesuf7 p'))+'</div></div></div></footer>'
(root/'footer.html').write_text(f)
for r in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/r['file'];d=json.loads(p.read_text());b=BeautifulSoup(d['body'],'lxml')
 for old in b.select('footer.mp-footer,footer.mp-live-footer,#SITE_FOOTER'):old.replace_with('@@FOOTER@@')
 d['body']=''.join(str(x) for x in b.body.contents);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
print('Restored measured live footer on all routes')
