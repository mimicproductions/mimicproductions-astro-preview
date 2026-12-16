from paths import ROOT
from bs4 import BeautifulSoup
from collections import Counter
from copy import copy
from urllib.parse import unquote
import json,re
root=ROOT/'src/data';routes=json.loads((root/'routes.json').read_text());pages={x['slug']:(x, json.loads((root/'pages'/x['file']).read_text())) for x in routes};catalog=json.loads((root/'project-cards.json').read_text());catalog_by={x['slug']:x for x in catalog}
reference=root/'live-project-index-captions.json'
if reference.exists():
 for c in json.loads(reference.read_text()):
  slug=unquote(c['href'].split('/project/')[-1]).strip('/');item=catalog_by.get('project/'+slug)
  if item:
   item['displayTitle']=c['title'];item['liveDescription']=' '.join(c['paragraphs']);item['referenceUrl']=c['href']
for item in catalog:
 item.setdefault('displayTitle',item['title']);item.setdefault('liveDescription',item['description']);item.setdefault('work','')
 pair=pages.get(item['slug'])
 if not pair:continue
 soup=BeautifulSoup(pair[1]['body'],'html.parser');facts={}
 for row in soup.select('.mp-project-facts>div'):
  dt=row.select_one('dt');dd=row.select_one('dd')
  if dt and dd:facts[dt.get_text(' ',strip=True).lower()]=dd.get_text(' ',strip=True)
 item['work']=facts.get('services','');item['displayTitle']=item.get('displayTitle') or item['title'];item['liveDescription']=item.get('liveDescription') or item['description']
(root/'project-caption-catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2))
def cls(x,*names):x['class']=list(dict.fromkeys(x.get('class',[])+list(names)))
def texttag(s,name,text,classes):
 x=s.new_tag(name,attrs={'class':classes});x.string=text;return x
def relevant(slug,title,exclude=''):
 words=set(re.findall(r'[a-z]{4,}',slug.replace('-',' ')+' '+title.lower()))-{'mimic','productions','services','service','production','project','your','with','that','from','character','characters'}
 aliases={'hair':['hair','groom','cloth','fashion'],'rigging':['rigging','rig','facial'],'scanning':['scanning','scan','photogrammetry'],'animation':['animation','motion capture'],'realtime':['real-time','realtime','unreal','live'],'medical':['aging','medical','health'],'advertising':['campaign','advertising','brand']}
 for key,vals in aliases.items():
  if key in slug:words.update(vals)
 def score(c):
  txt=(c['displayTitle']+' '+c['work']+' '+c['liveDescription']).lower();return sum((4 if w in c['work'].lower() else 1)*txt.count(w) for w in words)
 return sorted([c for c in catalog if c['slug']!=exclude and c.get('image')],key=score,reverse=True)
def figure(s,img=None,project=None):
 f=s.new_tag('figure',attrs={'class':'mp-story-figure'})
 if project:
  img=s.new_tag('img',src=project['image'],alt=project['displayTitle']);caption=project['displayTitle'];work=project['work']
 else:
  caption=re.sub(r'\s+',' ',re.sub(r'_v\d+|_UE|_JPG|\.png|\.jpg','',img.get('alt','')).replace('_',' ')).strip();work=''
  caption={'Griff Hair':'Griff: hair detail','Kojay lid texture':'Hair and texture detail','Kendall wet hair longer':'Wet hair detail'}.get(caption,caption)
 img['loading']='lazy';img['decoding']='async'
 if max(int(img.get('width') or 1600),int(img.get('height') or 1600))<900 and 'static.wixstatic.com/media/' in img.get('src','') and '/v1/' in img['src']:
  original=img['src'];base=original.split('/v1/')[0];img['data-original-src']=original;img['src']=base+'/v1/fit/w_1600,h_1400,q_90/'+original.rsplit('/',1)[-1]
 f.append(img)
 if caption:
  cap=s.new_tag('figcaption');cap.append(texttag(s,'span',caption,'mp-story-caption-title'))
  if work:cap.append(texttag(s,'span',work,'mp-story-caption-work'))
  f.append(cap)
 return f
def projectcard(s,item):
 a=s.new_tag('a',href='@@BASE@@/'+item['slug'],attrs={'class':'mp-project-tile'});im=s.new_tag('img',src=item['image'],alt=item['displayTitle'],attrs={'loading':'lazy','decoding':'async'});a.append(im);body=s.new_tag('div',attrs={'class':'mp-project-tile-copy'});title=texttag(s,'p',item['displayTitle'],'mp-project-tile-title');title['role']='heading';title['aria-level']='3';body.append(title);body.append(texttag(s,'p','WHAT WE DID','mp-project-tile-label'));body.append(texttag(s,'p',item['work'] or item['liveDescription'],'mp-project-tile-work'));a.append(body);return a
report={'pages':[],'splitSections':0,'restoredCards':0,'newProjectSections':0}
for slug,(route,d) in pages.items():
 s=BeautifulSoup(d['body'],'html.parser');main=s.select_one('main')
 if not main:continue
 before=Counter((x.name,x.get_text(' ',strip=True)) for x in main.select('h1,h2,h3') if x.get_text(strip=True));changed=False
 title=main.select_one('h1');related=relevant(slug,title.get_text(' ',strip=True) if title else '',slug)
 # Flatten nested Wix gallery cards and keep their real captions permanently visible.
 for grid in main.select('.mp-content-projects'):
  cls(grid,'mp-project-showcase')
  for a in grid.find_all('a',recursive=False):
   if a.select_one('.mp-project-tile-copy'):continue
   im=a.select_one('img');href=a.get('href','');key=unquote(href.split('@@BASE@@/')[-1].split('mimicproductions.com/')[-1]).strip('/');item=catalog_by.get(key);strings=list(a.stripped_strings);heads=list(a.select('h1,h2,h3'));name=heads[0].get_text(' ',strip=True) if heads else (strings[0] if strings else item['displayTitle'] if item else im.get('alt','') if im else '');desc=' '.join(strings[1:]) if len(strings)>1 else item['liveDescription'] if item else ''
   if not im:continue
   im=im.extract();heads=[h.extract() for h in heads];a.clear();a['class']=['mp-project-tile'];a.attrs.pop('target',None);a.append(im);body=s.new_tag('div',attrs={'class':'mp-project-tile-copy'})
   if heads:
    for h in heads:body.append(h)
   else:
    h=texttag(s,'p',name,'mp-project-tile-title');h['role']='heading';h['aria-level']='3';body.append(h)
   body.append(texttag(s,'p','WHAT WE DID','mp-project-tile-label'));body.append(texttag(s,'p',desc or item['work'] if item else desc,'mp-project-tile-work'));a.append(body);report['restoredCards']+=1;changed=True
 # Split long, flattened service copy at its existing headings, keeping all headings intact.
 if main.select_one('.mp-solution-hero') and not main.has_attr('data-editorial-sections'):
  main['data-editorial-sections']='1';cls(main,'mp-editorial-sections');changed=True
  for old in list(main.find_all('section',recursive=False)):
   if old.select_one('.mp-hero-copy,.mp-content-cards,.mp-content-projects,form,details') or 'mp-bottom-cta' in old.get('class',[]):continue
   box=old.select_one('.mp-content-copy')
   if not box or len(box.select('h2'))<2:continue
   tokens=box.select('h2,h3,h4,p,ul,ol,table,a.mp-pill,a.mp-content-link');ids={id(t) for t in tokens};tokens=[t for t in tokens if not any(id(a) in ids for a in t.parents)];groups=[];current=[]
   for node in tokens:
    if node.name=='h2' and current:groups.append(current);current=[]
    current.append(node.extract())
   if current:groups.append(current)
   images=[img.extract() for img in old.select('.mp-content-media img')];buckets=[[] for _ in groups]
   for index,img in enumerate(images):
    words=set(re.findall(r'[a-z]{4,}',img.get('alt','').lower()));scores=[len(words&set(re.findall(r'[a-z]{4,}',' '.join(n.get_text(' ',strip=True) for n in g if n.name in ['h2','h3']).lower()))) for g in groups];target=scores.index(max(scores)) if max(scores)>0 else min(index,len(groups)-1);buckets[target].append(img)
   for i,group in enumerate(groups):
    sec=s.new_tag('section',attrs={'class':'mp-story-section'});sec['data-story-variant']=['lead','feature','detail','wide','contrast'][i%5]
    if i==0 and old.get('id'):sec['id']=old['id']
    inner=s.new_tag('div',attrs={'class':'mp-story-inner'});copybox=s.new_tag('div',attrs={'class':'mp-story-copy'})
    for node in group:
     if node.name=='a' and not node.get_text(strip=True):node.string='Explore '+next((n.get_text(' ',strip=True) for n in group if n.name=='h2'),'service');node['class']=['mp-pill']
     copybox.append(node)
    inner.append(copybox);media=s.new_tag('div',attrs={'class':'mp-story-media'})
    for img in buckets[i]:media.append(figure(s,img=img))
    heading=copybox.select_one('h2');headingtext=heading.get_text(' ',strip=True).lower() if heading else ''
    if not media.contents and i%2==1 and related and len(copybox.get_text(' ',strip=True))>=100:
     media.append(figure(s,project=related[(i//2)%len(related)]));sec['data-story-variant']='feature' if i==1 else 'wide'
    if media.contents:inner.append(media);cls(sec,'mp-story-with-media');media['data-media-count']=str(len(media.select('img')))
    if len(copybox.get_text(' ',strip=True))<100:cls(sec,'mp-story-compact')
    sec.append(inner);old.insert_before(sec);report['splitSections']+=1
   old.decompose()
  # Give existing sections a deliberate visual rhythm rather than repeating equal halves.
  count=0
  for sec in main.find_all('section',recursive=False):
   if sec.select_one('.mp-hero-copy') or 'mp-bottom-cta' in sec.get('class',[]) or 'mp-story-section' in sec.get('class',[]):continue
   if sec.select_one('.mp-content-projects'):cls(sec,'mp-portfolio-section');continue
   if sec.select_one('.mp-client-logos,form,details'):continue
   if sec.select_one('.mp-content-inner'):
    cls(sec,'mp-designed-section');sec['data-section-pattern']=['feature','offset','gallery','compact'][count%4];count+=1
  # Use the original portfolio records for pages whose migrated body lost its project showcase.
  if not main.select_one('.mp-project-showcase') and related and slug not in {'contact-mimic-productions','privacy','careers'}:
   sec=s.new_tag('section',attrs={'class':'mp-portfolio-section mp-added-portfolio'});inner=s.new_tag('div',attrs={'class':'mp-portfolio-inner'});h=texttag(s,'p','Selected production work','mp-portfolio-title');h['role']='heading';h['aria-level']='2';inner.append(h);grid=s.new_tag('div',attrs={'class':'mp-project-showcase'})
   for item in related[:3]:grid.append(projectcard(s,item))
   inner.append(grid);sec.append(inner);cta=main.select_one('.mp-bottom-cta');cta.insert_before(sec) if cta else main.append(sec);report['newProjectSections']+=1
 # Refine existing project story/gallery compositions, without changing article reading layouts.
 if 'mp-case-study' in main.get('class',[]):
  cls(main,'mp-designed-case-study');changed=True
  for i,row in enumerate(main.select('.mp-case-story')):row['data-story-scale']='feature' if i==0 else 'detail' if i%2 else 'wide'
 if changed:
  after=Counter((x.name,x.get_text(' ',strip=True)) for x in main.select('h1,h2,h3') if x.get_text(strip=True))
  if before!=after:raise RuntimeError('Heading parity: '+slug)
  d['body']=str(s);(root/'pages'/route['file']).write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')));report['pages'].append(slug)
(root/'editorial-section-report.json').write_text(json.dumps(report,indent=2));print({k:len(v) if isinstance(v,list) else v for k,v in report.items()})
