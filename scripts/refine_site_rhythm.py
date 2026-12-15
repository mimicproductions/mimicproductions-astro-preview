from paths import ROOT
from bs4 import BeautifulSoup
from collections import Counter
import json,re
root=ROOT/'src/data';counts=Counter()
for route in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/route['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');main=s.select_one('main')
 if not main:continue
 before=Counter(re.findall(r'\w+',main.get_text(' ',strip=True)));touched=False
 for hero in main.select('.mp-viewport-hero'):
  for nav in hero.select('.mp-hero-copy > .mp-back,.mp-hero-copy > nav'):nav.attrs.pop('data-hero-secondary',None);touched=True
  if not hero.select_one('img,video'):
   hero['class']=list(dict.fromkeys(hero.get('class',[])+['mp-hero-text-only']));touched=True
 for cover in main.select('.mp-editorial-hero .mp-article-cover'):
  imgs=cover.select('img')
  if len(imgs)==1:
   img=imgs[0].extract()
   if cover.get_text(strip=True):
    caption=s.new_tag('section',attrs={'class':'mp-cover-caption'})
    for node in list(cover.children):caption.append(node.extract())
    cover.find_parent(class_='mp-editorial-hero').insert_after(caption);counts['cover captions']+=1
   cover.clear();cover.append(img);counts['article covers']+=1;touched=True
 if 'mp-clean-static' in main.get('class',[]):
  for section in list(main.select(':scope > section')):
   if 'mp-viewport-hero' in section.get('class',[]):continue
   if 'mp-service-hero' in section.get('class',[]):section['class']=[c for c in section['class'] if c!='mp-service-hero'];touched=True
   imgs=section.select('img')
   if len(imgs)>=5 and all('/2471da_' in x.get('src','') for x in imgs) and not section.get_text(strip=True):
    section['class']=['mp-service-clients'];inner=section.select_one('.mp-content-inner')
    if inner:inner['class']=['mp-client-logos']
    counts['client strips']+=1;touched=True
   if not section.select_one('img,video,iframe,form,h1,h2,h3,h4') and section.select('a') and section.get_text(' ',strip=True)==' '.join(a.get_text(' ',strip=True) for a in section.select('a')):
    previous=section.find_previous_sibling('section');hero=main.select_one('.mp-viewport-hero .mp-hero-copy')
    if previous and 'mp-viewport-hero' in previous.get('class',[]) and hero:
     for a in list(section.select('a')):a['data-hero-secondary']='';hero.append(a.extract())
     section.decompose();counts['isolated hero buttons']+=1;touched=True
   elif 'mp-recovered-content' in section.get('class',[]) and not section.select_one('img,video,iframe,form'):
    following=section.find_next_sibling('section');box=following.select_one('.mp-content-copy,.mp-prose-heading,.mp-prose-body') if following else None
    inner=section.select_one('.mp-content-inner')
    if box and inner:
     for child in reversed(list(inner.children)):box.insert(0,child.extract())
     section.decompose();counts['orphan labels merged']+=1;touched=True
 if 'mp-service-page' in main.get('class',[]):
  for inner in main.select('.mp-content-inner'):
   children=inner.find_all(recursive=False)
   if len(children)!=1 or 'mp-content-copy' not in children[0].get('class',[]):continue
   box=children[0]
   if box.select_one('.mp-inquiry-body'):continue
   heading=box.select_one('h2')
   if not heading or not box.select_one('p') or box.select_one('.mp-service-faq,.mp-faq-list'):continue
   section=inner.find_parent('section');section['class']=list(dict.fromkeys(section.get('class',[])+['mp-service-inquiry']))
   title=s.new_tag('div',attrs={'class':'mp-inquiry-title'});title.append(heading.extract())
   body=s.new_tag('div',attrs={'class':'mp-inquiry-body'})
   for node in list(box.children):
    if getattr(node,'name',None) and not node.get_text(strip=True) and not node.select_one('img,video,form'):continue
    body.append(node.extract())
   box.clear();box.append(title);box.append(body);counts['service inquiry layouts']+=1;touched=True
 for section in list(main.select('.mp-recovered-content')):
  if section.select_one('img,video,iframe,form'):continue
  following=section.find_next_sibling('section');inner=following.select_one('.mp-content-inner.mp-content-split') if following else None
  if inner and not inner.select_one(':scope > .mp-content-copy'):
   box=s.new_tag('div',attrs={'class':'mp-content-copy'})
   recovered=section.select_one('.mp-content-inner')
   if recovered:
    for node in list(recovered.children):box.append(node.extract())
    inner.insert(0,box);section.decompose();counts['section headings merged']+=1;touched=True
 for card in main.select('.mp-content-card'):
  blocks=card.find_all(recursive=False)
  if len(blocks)>=4 and len(blocks)%2==0 and all(blocks[i].get_text(strip=True)=='-' for i in range(0,len(blocks),2)):
   ul=s.new_tag('ul',attrs={'class':'mp-check-list'})
   for i in range(0,len(blocks),2):
    item=s.new_tag('li');item.append(blocks[i+1].extract());ul.append(item);blocks[i].decompose()
   card.append(ul);counts['bullet lists']+=1;touched=True
 for prose in main.select('.mp-prose'):
  for node in reversed(prose.select('div,p,h2,h3,h4,span')):
   if not node.get_text(strip=True).replace('\u200b','') and not node.select_one('img,video,iframe,form,input,button,svg') and not node.find_parent('form'):node.decompose()
 for table in main.select('.mp-prose table'):
  for cell in table.select('td,th'):
   if not cell.select_one(':scope > .mp-cell-value'):
    value=s.new_tag('div',attrs={'class':'mp-cell-value'})
    for child in list(cell.children):value.append(child.extract())
    cell.append(value)
  rows=table.select('tr')
  if not rows:continue
  cells=rows[0].find_all(['th','td'],recursive=False)
  labels=[x.get_text(' ',strip=True) for x in cells]
  if len(labels)<2:continue
  rows[0]['class']=list(dict.fromkeys(rows[0].get('class',[])+['mp-table-heading-row']))
  for row in rows[1:]:
   for i,cell in enumerate(row.find_all(['th','td'],recursive=False)):
    if i<len(labels):cell['data-label']=labels[i]
  if not table.find_parent(class_='mp-table-scroll'):
   wrap=s.new_tag('div',attrs={'class':'mp-table-scroll','role':'region','aria-label':'Comparison table','tabindex':'0'});table.wrap(wrap)
  counts['responsive tables']+=1;touched=True
 after=Counter(re.findall(r'\w+',main.get_text(' ',strip=True)))
 if before!=after:raise RuntimeError('Content changed: '+route['slug'])
 if touched:d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
print(dict(counts))
