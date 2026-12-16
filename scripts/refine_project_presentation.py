from paths import ROOT
from bs4 import BeautifulSoup
import json,re
root=ROOT/'src/data';manifest=root/'project-placeholder-omissions.json';omissions=json.loads(manifest.read_text()) if manifest.exists() else {};removed=0
empty=lambda t:re.sub(r'\s+','',t).lower() in {'','n/a','na','none','null','notavailable','notapplicable','-','—'}
for r in json.loads((root/'routes.json').read_text()):
 if not r['slug'].startswith('project/'):continue
 p=root/'pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');m=s.select_one('main');m['class']=list(dict.fromkeys(m.get('class',[])+['mp-refined-project']));items=omissions.setdefault(r['slug'],[])
 def discard(node):
  global removed
  items.extend([[x.name,x.get_text(' ',strip=True)] for x in node.select('h1,h2,h3')]);node.decompose();removed+=1
 for field in list(m.select('.mp-credits-grid>div,.mp-project-facts>div')):
  children=field.find_all(recursive=False)
  value=children[-1].get_text(' ',strip=True) if len(children)>1 else ''
  if empty(value):discard(field)
 for node in list(m.select('p,dd,.mp-credit-value')):
  if node.parent and empty(node.get_text(' ',strip=True)) and not node.select_one('img,video,a,input,button'):
   if node.name in ['h2','h3']:items.append([node.name,node.get_text(' ',strip=True)])
   node.decompose()
 for grid in list(m.select('.mp-credits-grid,.mp-project-facts')):
  if not grid.find(recursive=False):
   host=grid.find_parent('section')
   if host and not host.select_one('img,video'):discard(host)
   else:grid.decompose()
 d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
manifest.write_text(json.dumps(omissions,indent=2,ensure_ascii=False));print('Removed empty project fields:',removed)
