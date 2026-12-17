import json
from pathlib import Path
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parents[1]
r=next(x for x in json.loads((root/'src/data/routes.json').read_text()) if x['slug']=='about-mimic-productions')
p=root/'src/data/pages'/r['file'];d=json.loads(p.read_text());s=BeautifulSoup(d['body'],'html.parser');section=s.select_one('.mp-about-founder');row=section.select_one('.mp-about-founder-row');role=section.select_one('.mp-about-inner>h2')
if role:
 role['class']=list(dict.fromkeys(role.get('class',[])+['mp-founder-role']));row.select_one('div').insert(0,role.extract())
gallery=s.select_one('.mp-about-history-images')
if gallery and not gallery.parent.has_attr('data-film-carousel'):
 shell=s.new_tag('div',attrs={'class':'mp-founder-film-slider','data-film-carousel':'','role':'region','aria-label':"David Bennett film credits",'aria-roledescription':'carousel'});gallery.wrap(shell);gallery['tabindex']='0';gallery['aria-label']='Film credits, scroll to explore';controls=s.new_tag('div',attrs={'class':'mp-film-slider-controls'})
 for label,attr in [('Previous','data-film-prev'),('Next','data-film-next')]:
  b=s.new_tag('button',attrs={'type':'button',attr:'','class':'mp-pill'});b.string=label;controls.append(b)
 shell.append(controls)
d['body']=str(s);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
