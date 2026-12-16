from paths import ROOT
from bs4 import BeautifulSoup
root=ROOT/'src/data';s=BeautifulSoup((root/'footer.html').read_text(),'html.parser');about=s.select_one('.mp-live-footer-about');social=s.select_one('.mp-live-footer-socials')
if social and not social.find_parent(class_='mp-live-footer-about'):
 old=social.parent;heading=old.find('h3',recursive=False)
 if heading:heading['class']=['mp-footer-about-label'];about.append(heading.extract())
 about.append(social.extract())
newsletter=next((a for a in s.select('a') if 'linkedin.com/build-relation/newsletter-follow' in a.get('href','')),None)
community=s.select_one('[data-community-open]')
if not s.select_one('.mp-footer-actions') and newsletter and community:
 old=community.parent
 actions=BeautifulSoup('<div class="mp-footer-actions"><section class="mp-footer-action-card"><div class="mp-footer-action-copy"><p class="mp-footer-action-title">Mimic Newsletter</p><p>Subscribe to our newsletter on LinkedIn.</p></div></section><section class="mp-footer-action-card"><div class="mp-footer-action-copy"><p class="mp-footer-action-title">Join Our Community</p><p>Be part of what’s next. Stay connected.</p></div></section></div>','html.parser')
 newsletter['class']=['mp-live-footer-button','mp-newsletter-button'];newsletter['target']='_blank';newsletter['rel']=['noopener','noreferrer'];newsletter['aria-label']='Subscribe to the Mimic Productions newsletter on LinkedIn (opens in a new tab)';newsletter.clear()
 label=s.new_tag('span');label.string='Subscribe';newsletter.append(label)
 community['class']=['mp-live-footer-button','mp-community-button'];community['href']='#mp-community-dialog';community.clear()
 icon=BeautifulSoup('<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2M16 5a3 3 0 0 1 0 6M17 14a5 5 0 0 1 4 4v2"/></svg>','html.parser');community.append(icon.svg);label=s.new_tag('span');label.string='Join Our Community';community.append(label)
 cards=actions.select('.mp-footer-action-card');cards[0].append(newsletter.extract());cards[1].append(community.extract());s.select_one('.mp-live-footer-network').insert_before(actions.div)
 if not old.get_text(strip=True) and not old.select_one('a,img,button'):old.decompose()
newsletter=s.select_one('.mp-newsletter-button')
if newsletter:
 newsletter.clear();label=s.new_tag('span');label.string='Subscribe';newsletter.append(label)
community_card=s.select_one('.mp-community-button').find_parent(class_='mp-footer-action-card')
if community_card:community_card.select_one('.mp-footer-action-copy').find_all('p')[-1].string='Be part of what’s next. Stay connected.'
form=s.select_one('#mp-community-form')
if form:form['data-stay-on-page']='';form['data-success-message']='Thank you for joining our community. Your details have been received.'
(root/'footer.html').write_text(str(s))
print('Moved footer socials below the description and added newsletter/community action cards.')
