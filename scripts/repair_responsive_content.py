from paths import ROOT
from bs4 import BeautifulSoup
import json,re
root=ROOT/'src/data';changed=0
for r in json.loads((root/'routes.json').read_text()):
 if not r['slug'].startswith('services/'):continue
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'lxml');section=s.select_one('#comp-mty3sxxp')
 if not section or section.select_one('.mp-client-logos'):continue
 images=[];seen=set()
 for img in section.select('img[src]'):
  src=img['src'];key=src.split('/v1/')[0]
  if key in seen:continue
  seen.add(key);alt=img.get('alt','')
  if alt=='alt=""':alt='SXSW logo'
  alt=re.sub(r'\s+for motion capture for games\.?','',alt,flags=re.I)
  images.append((src,alt))
 if not images:continue
 section.clear();section['class']=section.get('class',[])+['mp-client-logo-section'];listing=s.new_tag('div',attrs={'class':'mp-client-logos','role':'list','aria-label':'Organisations featured on Mimic Productions'})
 for src,alt in images:
  item=s.new_tag('div',attrs={'role':'listitem'});img=s.new_tag('img',src=src,alt=alt,loading='lazy',decoding='async');item.append(img);listing.append(item)
 section.append(listing);d['body']=''.join(str(x) for x in s.body.contents);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')));changed+=1
print('Rebuilt responsive logo strips:',changed)
