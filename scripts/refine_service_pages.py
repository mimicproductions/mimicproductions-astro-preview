from paths import ROOT
from bs4 import BeautifulSoup
import json,copy
from native_faqs import render_faq
root=ROOT/'src/data';routes=json.loads((root/'routes.json').read_text());header=(root/'header.html').read_text()
for r in routes:
 if not r['slug'].startswith('services/'):continue
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');old=s.select_one('main')
 if 'mp-service-page' in old.get('class',[]):continue
 out=BeautifulSoup('<main class="mp-service-page"></main>','html.parser');main=out.main;sections=[]
 containers=old.select('section.wixui-section,section.mp-content-section')
 roots=[x for x in containers if not any(a in containers for a in x.parents)]
 for group in roots:
  parts=[copy.copy(group)] if 'mp-content-section' in group.get('class',[]) else [copy.copy(x) for x in group.select('.mp-content-section')]
  loose=[copy.copy(x) for x in group.select('.wixui-rich-text') if not x.find_parent(class_='mp-content-section')]
  for block in loose:
   for node in [block,*block.select('*')]:
    for key in list(node.attrs):
     if key not in {'href','target','rel'}:node.attrs.pop(key,None)
   block['class']=['mp-flow-copy']
   if not block.select_one('h1,h2,h3,h4') and len(block.get_text(strip=True))<65:block['class'].append('mp-content-eyebrow')
  widgets=group.select('[data-hook="faq-root"]')
  if parts:
   dest=parts[0].select_one('.mp-content-copy')
   for block in reversed(loose):dest.insert(0,block)
   sections.extend(parts)
  elif loose or widgets:
   sec=out.new_tag('section',attrs={'class':'mp-content-section mp-service-extra-content'});inner=out.new_tag('div',attrs={'class':'mp-content-inner'});sec.append(inner)
   dest=inner
   if widgets:
    disclosure=out.new_tag('details',attrs={'class':'mp-service-more-faqs'});summary=out.new_tag('summary');summary.string='More production questions';disclosure.append(summary);inner.append(disclosure);dest=disclosure
   for block in loose:dest.append(block)
   for widget in widgets:dest.append(render_faq(widget))
   sections.append(sec)
  if group.select_one('.mp-client-logos'):
   strip=out.new_tag('section',attrs={'class':'mp-service-clients','aria-label':'Selected clients'});strip.append(copy.copy(group.select_one('.mp-client-logos')));sections.append(strip)
 for i,sec in enumerate(sections):
  if 'mp-service-clients' in sec.get('class',[]):main.append(sec);continue
  for node in [sec,*sec.select('*')]:
   if node.get('id','').startswith('comp-'):del node['id']
  sec['class']=sec.get('class',[])+['mp-service-section'];sec['data-service-section']=str(i)
  if sec.select_one('h1'):
   sec['class'].append('mp-service-hero');img=sec.select_one('img')
   if img:img['loading']='eager';img['fetchpriority']='high'
   crumb=out.new_tag('nav',attrs={'class':'mp-service-breadcrumb','aria-label':'Breadcrumb'});a=out.new_tag('a',href='@@BASE@@/services-by-industry');a.string='Services';crumb.append(a);label=out.new_tag('span');label.string=' / '+r['slug'].split('/')[1].replace('-',' ').title();crumb.append(label);sec.select_one('.mp-content-copy').insert(0,crumb)
  if sec.select_one('.mp-content-cards'):
   sec['class'].append('mp-service-card-section')
   cards=sec.select_one('.mp-content-cards');items=cards.find_all('article',recursive=False)
   if all(x.select_one('.mp-content-number') for x in items):
    for x in sorted(items,key=lambda x:x.select_one('.mp-content-number').get_text(strip=True)):cards.append(x.extract())
  if sec.select_one('.mp-content-projects'):sec['class'].append('mp-service-projects')
  text=sec.get_text(' ',strip=True).lower()
  if 'frequently asked questions' in text and sec.select_one('.mp-content-cards'):
   sec['class'].append('mp-service-faqs');cards=sec.select_one('.mp-content-cards')
   for card in list(cards.find_all('article',recursive=False)):
    blocks=list(card.find_all(recursive=False))
    if not blocks:continue
    details=out.new_tag('details',attrs={'class':'mp-service-faq'});summary=out.new_tag('summary');summary.append(blocks[0].extract());details.append(summary);answer=out.new_tag('div',attrs={'class':'mp-service-faq-answer'})
    for block in blocks[1:]:answer.append(block.extract())
    details.append(answer);card.replace_with(details)
  main.append(sec)

 d['body']=header+str(main)+'@@FOOTER@@';d['native']=True;p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
print('Rebuilt 121 service detail pages with a native shared layout.')
