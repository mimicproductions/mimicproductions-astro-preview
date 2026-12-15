"""Read-only Wix content capture. Does not run JavaScript or submit analytics events."""
from paths import ROOT,SOURCE
from pathlib import Path
from urllib.parse import urlparse
import concurrent.futures,json,urllib.request,xml.etree.ElementTree as E,sys
ORIGIN='https://www.mimicproductions.com';SOURCE.mkdir(exist_ok=True);pages=SOURCE/'pages';pages.mkdir(exist_ok=True);refresh='--refresh' in sys.argv
ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
def get(url):
 if urlparse(url).hostname!='www.mimicproductions.com':raise ValueError('Unexpected source host: '+url)
 request=urllib.request.Request(url,headers={'User-Agent':'MimicProductionsMigrationSourceReview/1.0'})
 return urllib.request.urlopen(request,timeout=60).read().decode()
site=get(ORIGIN+'/sitemap.xml');(SOURCE/'sitemap.xml').write_text(site);urls=[]
for loc in E.fromstring(site).findall('.//s:loc',ns):
 data=get(loc.text);(pages/urlparse(loc.text).path.lstrip('/')).write_text(data);urls.extend(x.text for x in E.fromstring(data).findall('.//s:loc',ns))
urls=sorted(set(urls));(SOURCE/'urls.json').write_text(json.dumps(urls,indent=2))
def save(url):
 slug=urlparse(url).path.strip('/') or 'index';p=pages/(slug+'.html');p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and not refresh:return {'url':url,'cached':True,'ok':True}
 try:p.write_text(get(url));return {'url':url,'ok':True}
 except Exception as e:return {'url':url,'ok':False,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:results=list(pool.map(save,urls+[ORIGIN+'/services-by-industry']))
if (pages/'index.html').exists():(SOURCE/'home.html').write_text((pages/'index.html').read_text())
(SOURCE/'crawl-results.json').write_text(json.dumps(results,indent=2));failed=[r for r in results if not r['ok']];print('Source routes:',len(results),'failed:',len(failed));print(json.dumps(failed,indent=2));sys.exit(bool(failed))
