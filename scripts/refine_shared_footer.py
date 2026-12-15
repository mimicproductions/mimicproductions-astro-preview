from paths import ROOT
from bs4 import BeautifulSoup
import json,copy
root=ROOT/'src/data';s=BeautifulSoup((root/'footer.html').read_text(),'html.parser');about=s.select_one('.mp-live-footer-about');h=about.select_one('h2');h['class']=['mp-footer-about-label']
if not about.select_one('.mp-footer-brand'):
 header=BeautifulSoup((root/'header.html').read_text(),'html.parser');brand=copy.copy(header.select_one('.mp-brand'));brand['class']=['mp-footer-brand'];brand['aria-label']='Mimic Productions home';about.insert(0,brand)
community=next(a for a in s.select('a') if a.get_text(strip=True)=='Join Our Community');community['href']='#join-community';community['data-community-open']='';community['aria-haspopup']='dialog';community['aria-controls']='mp-community-dialog'
if not s.select_one('#mp-community-dialog'):
 dialog=BeautifulSoup('<dialog id="mp-community-dialog" class="mp-community-dialog" aria-labelledby="mp-community-title"><button type="button" class="mp-dialog-close" aria-label="Close community signup">×</button><div class="mp-dialog-copy"><p class="mp-dialog-title" id="mp-community-title">Join Our Community</p><p>Get news and updates from Mimic Productions.</p></div><div class="mp-community-form-slot"></div></dialog>','html.parser');config=json.loads((root/'community-config.json').read_text());form=BeautifulSoup('<form class="mp-enquiry-form" data-mp-enquiry novalidate><div class="mp-form-fields"></div><p class="mp-form-status" role="status" aria-live="polite">Connecting form…</p><button type="submit" class="mp-pill" disabled>Sign up</button><p class="mp-form-privacy"><a href="@@BASE@@/privacy">Privacy policy</a></p></form>','html.parser');form.form['id']='mp-community-form';form.form['data-form-id']=config['formId'];form.form['data-success-message']='Thank you for joining our community.';dialog.select_one('.mp-community-form-slot').append(form.form);s.footer.append(dialog.dialog)
(root/'footer.html').write_text(str(s))
