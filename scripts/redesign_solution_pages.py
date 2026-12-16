from paths import ROOT
from bs4 import BeautifulSoup
from collections import Counter
import json,re
from copy import copy as copy_tag
root=ROOT/'src/data';dimensions_path=root/'media-dimensions.json';dimensions=json.loads(dimensions_path.read_text()) if dimensions_path.exists() else {}
header=BeautifulSoup((root/'header.html').read_text(),'html.parser');solution_slugs={'3d-character-services','3d-industries'}
for menu in header.select('.mp-dropdown')[:2]:solution_slugs.update(a.get('href','').replace('@@BASE@@/','') for a in menu.select('.mp-mega-card'))
exclude={'privacy','careers','cn','freelance-photogrammetry-motion-capture-berlin','mimicverse'}
report=[]
def unique_classes(node,*classes):node['class']=list(dict.fromkeys(node.get('class',[])+list(classes)))
def button(s,label,href,classes='mp-pill'):
 a=s.new_tag('a',href=href,attrs={'class':classes});a.string=label;return a
for route in json.loads((root/'routes.json').read_text()):
 p=root/'pages'/route['file'];data=json.loads(p.read_text());s=BeautifulSoup(data['body'],'html.parser');main=s.select_one('main')
 if not main:continue
 headings_before=Counter((x.name,x.get_text(' ',strip=True)) for x in main.select('h1,h2,h3') if x.get_text(strip=True))
 solution=route['slug'].startswith('services/') or route['slug'] in solution_slugs or ('mp-static-page' in main.get('class',[]) and route['slug'] not in exclude)
 if solution:
  unique_classes(main,'mp-solution-page')
  hero=main.select_one('.mp-viewport-hero')
  if hero:
   unique_classes(hero,'mp-solution-hero');copy=hero.select_one('.mp-hero-copy')
   if copy and not copy.select_one('.mp-solution-hero-actions'):
    actions=s.new_tag('div',attrs={'class':'mp-solution-hero-actions'});actions.append(button(s,'Discuss your project','@@BASE@@/contact-mimic-productions','mp-pill mp-hero-primary'))
    first=next((x for x in main.find_all('section',recursive=False) if x is not hero and not x.find_parent(class_='mp-viewport-hero') and not x.select_one('.mp-client-logos') and 'mp-service-clients' not in x.get('class',[])),None)
    if first:
     if not first.get('id'):first['id']='mp-solution-content'
     actions.append(button(s,'Explore services','#'+first['id'],'mp-pill mp-hero-secondary'))
    copy.append(actions)
  for section in main.find_all('section',recursive=False):
   if section is hero or section.select_one('.mp-client-logos') or 'mp-service-clients' in section.get('class',[]):continue
   unique_classes(section,'mp-solution-section')
   if section.select_one('.mp-content-media'):unique_classes(section,'mp-solution-media-section')
  for card in main.select('.mp-content-card'):
   links=card.select('a');title=card.select_one('h2,h3,h4')
   if len(links)==1 and title and not links[0].get_text(strip=True) and not links[0].select_one('img'):
    a=links[0].extract();a['aria-label']=title.get_text(' ',strip=True);unique_classes(a,'mp-solution-card-link')
    for child in list(card.children):a.append(child.extract())
    card.append(a)
  for img in main.select('img'):
   dim=dimensions.get(img.get('src',''))
   if dim:img['width']=str(dim['width']);img['height']=str(dim['height'])
   if hero and hero in img.parents:img['loading']='eager';img['fetchpriority']='high'
   else:img['loading']='lazy'
  if route['slug']=='3d-character-services' and not main.has_attr('data-character-design'):
   main['data-character-design']='1';unique_classes(main,'mp-character-services-page')
   sections=main.find_all('section',recursive=False);catalog=sections[1];intro=sections[2];unique_classes(catalog,'mp-character-index');unique_classes(intro,'mp-character-intro')
   # Match the existing descriptions to their actual service destinations.
   cards={c.select_one('h3').get_text(' ',strip=True):c for c in catalog.select('.mp-content-card')};mapping={'Rigging':'Rendering','Rendering':'Animation','Model/Texture':'Rigging','Animation':'Model/Texture'}
   descriptions={k:c.select_one('p').extract() for k,c in cards.items() if k in mapping}
   for dest,origin in mapping.items():
    target=cards[dest].select_one('.mp-solution-card-link') or cards[dest];target.append(descriptions[origin])
   grid=catalog.select_one('.mp-content-cards')
   for name in ['AI Avatars','Scanning','Model/Texture','Rigging','Motion Capture','Animation','Hair/Cloth','Realtime Assets','Rendering']:
    grid.append(cards[name].extract())
   # A short section label makes the long original H1 easier to place.
   copy=hero.select_one('.mp-hero-copy');kicker=s.new_tag('p',attrs={'class':'mp-solution-kicker'});kicker.string='3D CHARACTER SERVICES';copy.insert(0,kicker)
   hero.insert_after(intro.extract())
   stage=0
   for section in sections[3:-1]:
    copy=section.select_one('.mp-content-copy')
    if not copy:continue
    stage+=1;unique_classes(section,'mp-character-stage');copy['data-step']=f'{stage:02d} / CHARACTER PIPELINE'
    for node in list(copy.find_all('p',recursive=False)):
     if len(node.get_text(strip=True))<45:node.decompose()
    for para in copy.select('p'):
     for br in list(para.select('br')):
      if not str(br.previous_sibling or '').strip():br.decompose()
    link=copy.select_one('a.mp-pill')
    if link:
     heading=section.select_one('h2');label=heading.get_text(' ',strip=True).title() if heading else 'Service';link.clear();link.string='Explore '+label;link['aria-label']='Explore '+label
  if route['slug']=='3d-character-services' and not main.has_attr('data-character-hero'):
   main['data-character-hero']='1';box=hero.select_one('.mp-hero-copy');media=hero.select_one('.mp-media');source_image=main.select_one('.mp-character-stage img')
   if box and media and source_image:
    captions=[x.extract() for x in list(box.find_all(recursive=False)) if x.has_attr('data-hero-secondary')]
    box.extract();media.extract();hero.clear();hero['class']=['mp-static-hero','mp-viewport-hero','mp-solution-hero','mp-character-hero'];box['class']=['mp-hero-copy']
    inner=s.new_tag('div',attrs={'class':'mp-hero-inner'});visual=s.new_tag('div',attrs={'class':'mp-hero-visual'});portrait=copy_tag(source_image);portrait['loading']='eager';portrait['fetchpriority']='high';visual.append(portrait);inner.append(box);inner.append(visual);hero.append(inner)
    reel=s.new_tag('section',attrs={'class':'mp-content-section mp-solution-section mp-character-showreel'});reel_inner=s.new_tag('div',attrs={'class':'mp-content-inner'});media['class']=['mp-content-media','mp-video-panel'];reel_inner.append(media)
    for video in media.select('video'):video['controls']='';video['preload']='none';video.attrs.pop('loop',None);video.attrs.pop('muted',None)
    for caption in captions:caption.attrs.pop('data-hero-secondary',None);reel_inner.append(caption)
    reel.append(reel_inner);main.select_one('.mp-character-index').insert_after(reel)
  # Hero jump links should start at content, not at a client-logo strip.
  if hero:
   first=next((x for x in main.find_all('section',recursive=False) if x is not hero and not x.select_one('.mp-client-logos') and 'mp-service-clients' not in x.get('class',[])),None)
   jump=hero.select_one('.mp-hero-secondary')
   if first and jump:
    if not first.get('id'):first['id']='mp-solution-details'
    jump['href']='#'+first['id']
  for card in main.select('.mp-content-card'):
   for empty in reversed(card.select('div')):
    if not empty.get_text(strip=True).replace('\u200b','') and not empty.select_one('img,video,iframe,a'):empty.decompose()
  report.append(route['slug'])
 # Use one consistent bottom CTA on every page, keeping existing copy and headings.
 if route['slug'] and not main.select_one(':scope > .mp-bottom-cta'):
  existing=main.select_one('.mp-project-cta') or main.select_one('.mp-service-inquiry');project_links=main.select_one('.mp-project-links') if 'mp-case-study' in main.get('class',[]) else None
  if not existing:
   sections=main.find_all('section',recursive=False)
   if sections:
    last=sections[-1];text=last.get_text(' ',strip=True);contact=any('contact-mimic-productions' in a.get('href','') for a in last.select('a'))
    if contact and len(text)<1300 and not last.select_one('img,video,iframe,form,details'):existing=last
  outer=s.new_tag('section',attrs={'class':'mp-bottom-cta','id':'mp-page-cta'});inner=s.new_tag('div',attrs={'class':'mp-cta-inner'});copy=s.new_tag('div',attrs={'class':'mp-cta-copy'});actions=s.new_tag('div',attrs={'class':'mp-cta-actions'})
  if existing:
   for a in list(existing.select('a.mp-pill,a.mp-button,a[data-testid="linkElement"]')):actions.append(a.extract())
   if project_links:
    for a in list(project_links.select('a')):actions.append(a.extract())
    project_links.decompose()
   for wrapper in reversed(existing.select('.mp-content-inner,.mp-text-inner,.mp-content-copy,.mp-prose-heading,.mp-prose-body,.mp-inquiry-title,.mp-inquiry-body')):wrapper.unwrap()
   for node in list(existing.children):copy.append(node.extract())
   existing.replace_with(outer)
  else:
   heading=s.new_tag('p',attrs={'class':'mp-cta-heading','role':'heading','aria-level':'2'});desc=s.new_tag('p')
   if route['slug']=='contact-mimic-productions':heading.string='Explore what we create.';desc.string='Discover our work in digital humans, character animation and motion capture.';actions.append(button(s,'Explore projects','@@BASE@@/project'))
   elif route['slug']=='privacy':heading.string='Need more information?';desc.string='Contact Mimic Productions with questions about our policies.';actions.append(button(s,'Contact our team','@@BASE@@/contact-mimic-productions'))
   elif route['slug'] in {'careers','freelance-photogrammetry-motion-capture-berlin'}:heading.string='Let’s work together.';desc.string='Explore our opportunities and get in touch with the team.';actions.append(button(s,'Contact our team','@@BASE@@/contact-mimic-productions'))
   elif data.get('lang','').startswith('zh'):heading.string='想讨论您的项目？';desc.string='联系我们，了解适合您制作需求的方案。';actions.append(button(s,'联系我们','@@BASE@@/contact-mimic-productions'))
   else:heading.string='Have a project in mind?';desc.string='Tell us what you want to create. Let’s talk about the right approach for your production.';actions.append(button(s,'Discuss your project','@@BASE@@/contact-mimic-productions'))
   copy.append(heading);copy.append(desc);dialog=main.find('dialog',recursive=False)
   if dialog:dialog.insert_before(outer)
   else:main.append(outer)
  if not actions.select_one('a,button'):actions.append(button(s,'Discuss your project','@@BASE@@/contact-mimic-productions'))
  for i,a in enumerate(actions.select('a')):unique_classes(a,'mp-pill','mp-cta-button');a['data-cta-variant']='primary' if i==0 else 'secondary'
  # Empty layout wrappers should not reserve rows inside the callout.
  for node in reversed(copy.select('div')):
   if not node.get_text(strip=True) and not node.select_one('img,video,form'):node.decompose()
  if route['slug']=='3d-character-services' and not copy.select_one('p'):
   desc=s.new_tag('p');desc.string='Tell us about your character and production. We’ll help plan the next step.';copy.append(desc)
  for br in list(copy.select('br')):
   if not str(br.next_sibling or '').strip():br.decompose()
  inner.append(copy);inner.append(actions);outer.append(inner)
 if route['slug']=='3d-character-services':
  cta_copy=main.select_one('.mp-bottom-cta .mp-cta-copy')
  if cta_copy and not cta_copy.select_one('p'):
   desc=s.new_tag('p');desc.string='Tell us about your character and production. We’ll help plan the next step.';cta_copy.append(desc)
 if route['slug']=='3d-character-services':
  studio=main.select_one('.mp-character-showreel video')
  if studio:
   studio.attrs.pop('controls',None);studio['autoplay']='';studio['muted']='';studio['loop']='';studio['playsinline']='';studio['preload']='metadata';studio['data-studio-autoplay']=''
 headings_after=Counter((x.name,x.get_text(' ',strip=True)) for x in main.select('h1,h2,h3') if x.get_text(strip=True))
 if headings_before!=headings_after:raise RuntimeError('Heading parity failed: '+route['slug'])
 data['body']=str(s);p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
print('Redesigned solution pages:',len(report));print('Added/refined shared bottom CTAs on every route.')
(root/'solution-page-slugs.json').write_text(json.dumps(report,indent=2))
