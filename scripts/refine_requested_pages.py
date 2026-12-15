from paths import ROOT
from bs4 import BeautifulSoup
import json,copy,re,math
root=ROOT/'src/data';routes=json.loads((root/'routes.json').read_text());header=(root/'header.html').read_text();config=json.loads((root/'enquiry-config.json').read_text())
def clone(x):
 if not x:return None
 y=copy.copy(x)
 for n in [y,*y.select('*')]:
  for k in list(n.attrs):
   if k not in {'src','href','alt','poster','controls','muted','loop','playsinline','preload','loading','decoding','class','id','target','rel','colspan','rowspan','datetime','aria-label'}:del n[k]
 return y
def form_html(id):
 s=BeautifulSoup('<form class="mp-enquiry-form" data-mp-enquiry novalidate><div class="mp-form-fields"></div><p class="mp-form-status" role="status" aria-live="polite">Connecting form…</p><button type="submit" class="mp-pill" disabled>Send enquiry</button><p class="mp-form-privacy"><a href="@@BASE@@/privacy">Privacy policy</a></p></form>','html.parser');f=s.form;f['id']=id
 for field in config['form']['formFields']:
  if field['fieldType']!='INPUT':continue
  opt=field['inputOptions'];typ=opt.get('stringOptions',{});view=typ.get('textInputOptions') or typ.get('phoneInputOptions') or {};target=opt['target'];textarea=field['identifier']=='TEXT_AREA';wrap=s.new_tag('div',attrs={'class':'mp-form-field'+(' mp-form-field-wide' if textarea else '')});label=s.new_tag('label',attrs={'for':id+'-'+target});label.string=view.get('label','')+(' *' if opt.get('required') else '');wrap.append(label)
  control=s.new_tag('textarea' if textarea else 'input',attrs={'id':id+'-'+target,'name':target})
  if textarea:control['rows']='5'
  else:control['type']='email' if typ.get('validation',{}).get('format')=='EMAIL' else 'tel' if field['identifier']=='CONTACTS_PHONE' else 'text'
  if opt.get('required'):control['required']=''
  if typ.get('validation',{}).get('maxLength'):control['maxlength']=typ['validation']['maxLength']
  wrap.append(control);error=s.new_tag('span',attrs={'class':'mp-field-error','id':id+'-'+target+'-error'});wrap.append(error);f.select_one('.mp-form-fields').append(wrap)
 return f
for r in routes:
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');main=s.select_one('main');touched=False
 if not main:continue
 if r['slug']=='':
  image=main.select_one('.mp-studio>img')
  if image:image['src']='@@BASE@@/assets/mimic-studio-cutout.png'
  section=main.select_one('.mp-enquiry')
  if section and not section.select_one('[data-mp-enquiry]'):
   # Keep both source headings and the original project description.
   for x in section.select('.mp-preview-note,.mp-pill'):x.decompose()
   target=section.find_all('div',recursive=False)[-1];target.append(form_html('mp-home-enquiry'))
  touched=True
 if r['slug']=='contact-mimic-productions' and not main.select_one('[data-mp-enquiry]'):
  notice=main.select_one('.mp-contact-handoff')
  if notice:notice.replace_with(form_html('mp-contact-enquiry'));touched=True
 if r['slug']=='project' and 'mp-project-index' not in main.get('class',[]):
  main['class']=main.get('class',[])+['mp-project-index'];h1=main.h1;hero=s.new_tag('header',attrs={'class':'mp-project-index-hero'});left=s.new_tag('div');k=s.new_tag('p',attrs={'class':'mp-index-kicker'});k.string='SELECTED WORK';left.append(k);left.append(h1.extract());right=s.new_tag('div');intro=s.new_tag('p');intro.string='Digital humans, character animation and motion capture, created for film, music, fashion and live experiences.';right.append(intro);hero.append(left);hero.append(right);main.insert(0,hero)
  grid=main.select_one('.mp-blog-grid');grid['id']='mp-project-grid'
  featured=next((a for a in grid.select('article') if 'the-matrix-resurrections' in a.a.get('href','')),grid.article);feature=s.new_tag('section',attrs={'class':'mp-project-feature'});feature.append(featured.extract());grid.insert_before(feature)
  tools=s.new_tag('div',attrs={'class':'mp-project-tools'});label=s.new_tag('label',attrs={'for':'mp-project-search'});label.string='Explore the work';search=s.new_tag('input',attrs={'type':'search','id':'mp-project-search','placeholder':'Search projects, clients or services','aria-controls':'mp-project-grid'});tools.append(label);tools.append(search);grid.insert_before(tools);count=s.new_tag('p',id='mp-project-results',attrs={'role':'status','aria-live':'polite'});tools.append(count)
  for a in grid.select('article img'):
   if not a.get('alt'):a['alt']=a.find_parent('article').select_one('h2,.mp-card-title').get_text(' ',strip=True)
  touched=True
 if r['slug'].startswith('post/') and 'mp-editorial-article' not in main.get('class',[]):
  main['class']=main.get('class',[])+['mp-editorial-article'];article=main.select_one('article');head=article.select_one('header');head['class']=['mp-article-header'];crumb=main.select_one('nav');head.insert(0,crumb.extract());k=s.new_tag('p',attrs={'class':'mp-index-kicker'});k.string='MIMIC PRODUCTIONS JOURNAL';head.h1.insert_before(k)
  prose=article.select_one('.mp-prose');semantic={'p','h2','h3','h4','h5','h6','figure','ul','ol','table','blockquote','iframe','video','details','hr','a'};blocks=[]
  for x in prose.select(','.join(semantic)):
   if any(a.name in semantic for a in x.parents if a!=prose):continue
   if x.name=='p' and not x.get_text(strip=True) and not x.select_one('img'):continue
   blocks.append(clone(x))
  prose.clear()
  for x in blocks:
   for z in x.select('[id="viewer-"],div:empty'):z.attrs.pop('id',None)
   prose.append(x)
  first=prose.find(recursive=False)
  if first and first.name=='figure' and first.select_one('img'):
   first['class']=first.get('class',[])+['mp-article-cover'];head.append(first.extract())
  layout=s.new_tag('div',attrs={'class':'mp-article-layout'});aside=s.new_tag('aside',attrs={'class':'mp-article-aside','aria-label':'Article navigation'});details=s.new_tag('details',attrs={'class':'mp-article-contents','open':''});summary=s.new_tag('summary');summary.string='On this page';details.append(summary);nav=s.new_tag('nav',attrs={'aria-label':'Table of contents'});used=set()
  for i,h in enumerate(prose.select('h2')):
   ident=re.sub('[^a-z0-9]+','-',h.get_text(' ',strip=True).lower()).strip('-')[:85] or 'section'
   if ident in used:ident+='-'+str(i)
   used.add(ident);h['id']=ident;a=s.new_tag('a',href='#'+ident);a.string=h.get_text(' ',strip=True);nav.append(a)
  details.append(nav);aside.append(details);back=s.new_tag('a',href='@@BASE@@/blog',attrs={'class':'mp-article-back'});back.string='Back to all articles';aside.append(back);layout.append(aside);prose.replace_with(layout);layout.append(prose)
  meta=head.select_one('.mp-article-meta');words=len(prose.get_text(' ',strip=True).split());reading=s.new_tag('span',attrs={'class':'mp-reading-time'});reading.string=' · '+str(max(1,math.ceil(words/220)))+' min read';meta.append(reading)
  touched=True
 if touched:d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
print('Refined homepage, contact form, project index and individual articles.')
