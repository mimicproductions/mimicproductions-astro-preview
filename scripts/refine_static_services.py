from paths import ROOT
from bs4 import BeautifulSoup
import json,copy
root=ROOT/'src/data';header=(root/'header.html').read_text();h=BeautifulSoup(header,'html.parser');slugs={a['href'].replace('@@BASE@@/','') for a in h.select('.mp-dropdown')[0].select('.mp-mega-card')};slugs.add('3d-character-services')
all_routes=json.loads((root/'routes.json').read_text())
slugs.update(r['slug'] for r in all_routes if '/' not in r['slug'] and any(word in r['slug'] for word in ['animation','rigging','motion-capture','scanning','3d-model','ai-avatar','3d-character','3d-render','hair','realtime','digital-human','digital-double']))
for r in json.loads((root/'routes.json').read_text()):
 if r['slug'] not in slugs:continue
 path=root/'pages'/r['file'];d=json.loads(path.read_text());s=BeautifulSoup(d['body'],'html.parser');old=s.select_one('main')
 if 'mp-service-static' in old.get('class',[]):continue
 tokens=old.select('.mp-scene,.mp-content-section,.mp-text-section,.mp-client-logo-section');tokens=[x for x in tokens if not any(a in tokens for a in x.parents)]
 # Keep every meaningful rich-text block before replacing the original canvas.
 all_text=' '.join(old.stripped_strings);selected=' '.join(' '.join(x.stripped_strings) for x in tokens)
 if all_text!=selected or len(old.select('img'))!=sum(len(x.select('img')) for x in tokens):
  old['class']=old.get('class',[])+['mp-service-static'];d['body']=str(s)
 else:
  out=BeautifulSoup('<main class="mp-native-home mp-service-static"></main>','html.parser');main=out.main
  for token in tokens:
   node=copy.copy(token)
   for x in [node,*node.select('*')]:
    if x.get('id','').startswith('comp-'):del x['id']
   main.append(node)
  d['body']=header+str(main)+'@@FOOTER@@';d['native']=True
 path.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
print('Refined main service pages alongside the industry-specific service routes.')
