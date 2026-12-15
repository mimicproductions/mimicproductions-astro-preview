from pathlib import Path
from collections import Counter
import json,os,re,sys
from urllib.parse import unquote
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parents[1];baseline=json.loads((root/'src/data/seo-baseline.json').read_text());routes=json.loads((root/'src/data/routes.json').read_text());errors=[];warnings=[];base=os.environ.get('PREVIEW_BASE','').rstrip('/');slugs={r['slug'] for r in routes}
def norm(s):return re.sub(r'\s+',' ',s).strip()
for b in baseline:
 p=root/'dist'/b['slug']/'index.html' if b['slug'] else root/'dist/index.html'
 if not p.exists():errors.append(f"Missing route: {b['slug']}");continue
 s=BeautifulSoup(p.read_text(),'lxml');slug=b['slug']
 if not s.title or s.title.get_text()!=b['title']:errors.append(f'{slug}: changed title')
 for selector,attr,key in [('meta[name="description"]','content','description'),('link[rel="canonical"]','href','canonical')]:
  if [x.get(attr) for x in s.select(selector)]!=b[key]:errors.append(f'{slug}: changed {key}')
 actual=Counter((x.name,norm(x.get_text(' ',strip=True))) for x in s.select('h1,h2,h3'));expected=Counter((tag,norm(text)) for tag,text in b['headings'])
 missing=expected-actual
 if missing:errors.append(f'{slug}: missing source headings {dict(missing)}')
 social=[(x.get('property') or x.get('name'),x.get('content')) for x in s.select('meta[property^="og:"],meta[name^="twitter:"],meta[property^="twitter:"]')]
 if social!=[tuple(x) for x in b['social']]:errors.append(f'{slug}: changed social metadata')
 ld=[x.get_text() for x in s.select('script[type="application/ld+json"]')]
 try:
  if [json.loads(x) for x in ld]!=[json.loads(x) for x in b['jsonld']]:errors.append(f'{slug}: changed structured data')
 except Exception as e:errors.append(f'{slug}: invalid structured data {e}')
 if not s.select_one('meta[name="robots"][content="noindex, nofollow"]'):errors.append(f'{slug}: missing preview noindex')
 for x in s.select('script'):
  if x.get('type')!='application/ld+json' and (x.get('src') or '').split('?')[0]!=base+'/assets/headless.js':errors.append(f'{slug}: unexpected executable script')
 for x in s.select('[onclick],[onload],iframe,object,embed'):errors.append(f'{slug}: unexpected executable/embed element {x.name}')
 for a in s.select('a[href]'):
  href=a['href'].split('?')[0].split('#')[0]
  if href.startswith('/') and not href.startswith('//'):
   if base and href.startswith(base+'/'):href=href[len(base):]
   target=unquote(href.strip('/'))
   if target and target not in slugs and not (root/'public'/target).exists():warnings.append({'from':slug,'href':a['href']})
result={'routes':len(routes),'baselineRoutes':len(baseline),'errors':errors,'internalLinkWarnings':warnings,'passed':not errors};(root/'seo-check-results.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='internalLinkWarnings'},indent=2));print('Internal link warnings:',len(warnings));sys.exit(bool(errors))
