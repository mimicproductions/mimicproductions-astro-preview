from paths import ROOT
from bs4 import BeautifulSoup
import json,re
root=ROOT/'src/data';report=[]
def order_cards(grid):
 cards=grid.select('.mp-prose-detail-card');keys=[re.fullmatch(r'(?:Problem\s*)?(\d{1,2})',x.find('p').get_text().strip(),re.I) if x.find('p') else None for x in cards]
 if cards and all(keys):
  for _,card in sorted(zip([int(x.group(1)) for x in keys],cards),key=lambda x:x[0]):grid.append(card.extract())
for r in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');m=s.select_one('main')
 if 'mp-clean-static' not in m.get('class',[]) or r['slug']=='privacy':continue
 changed=False
 for sec in m.select('.mp-prose-section'):
  body=sec.select_one('.mp-prose-body');inner=sec.select_one('.mp-text-inner')
  if not body:continue
  if len(body.get_text(' ',strip=True))<500 and not body.select_one('h4,ul,ol') and len(body.find_all(recursive=False))<6:continue
  inner['class']=list(dict.fromkeys(inner.get('class',[])+['mp-balanced-prose']));changed=True
  if body.select_one('.mp-prose-cards'):
   grid=body.select_one('.mp-prose-cards');grid['data-card-count']=str(len(grid.select('.mp-prose-detail-card')));order_cards(grid);continue
  if body.select_one('h4'):
   nodes=[]
   for block in list(body.find_all(recursive=False)):
    if 'mp-copy-block' in block.get('class',[]):nodes.extend(list(block.find_all(recursive=False)))
    else:nodes.append(block)
   grid=s.new_tag('div',attrs={'class':'mp-prose-cards'});card=None
   for node in nodes:
    text=node.get_text(' ',strip=True)
    if node.name=='p' and (text.isdigit() or text.lower().startswith('problem ') and len(text)<25):
     card=s.new_tag('article',attrs={'class':'mp-prose-detail-card'});grid.append(card);card.append(node.extract())
    elif node.name=='h4':
     if card is None or card.select_one('h4'):card=s.new_tag('article',attrs={'class':'mp-prose-detail-card'});grid.append(card)
     card.append(node.extract())
    elif card is not None:card.append(node.extract())
    else:node['class']=node.get('class',[])+['mp-prose-grid-intro'];grid.append(node.extract())
   grid['data-card-count']=str(len(grid.select('.mp-prose-detail-card')));order_cards(grid);body.clear();body.append(grid)
  else:body['class']=list(dict.fromkeys(body.get('class',[])+['mp-flowing-prose']))
 if r['slug']=='cn':
  for inner in m.select('.mp-balanced-media'):inner['class']=list(dict.fromkeys(inner.get('class',[])+['mp-full-row-media']));changed=True
 if changed:d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')));report.append(r['slug'])
(root/'balanced-static-prose-report.json').write_text(json.dumps(report,indent=2));print('Balanced static pages:',len(report))
