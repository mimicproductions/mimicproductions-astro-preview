from bs4 import BeautifulSoup

def render_faq(widget):
 soup=BeautifulSoup('<div class="mp-faq-list"></div>','html.parser');root=soup.div
 for button in widget.select('button[data-hook="accordion-item-header"]'):
  heading=button.select_one('h3');question=heading.get_text(' ',strip=True) if heading else button.get_text(' ',strip=True)
  if not question:continue
  answer=widget.find(id=button.get('aria-controls',''))
  details=soup.new_tag('details');summary=soup.new_tag('summary');title=soup.new_tag('h3');title.string=question;summary.append(title);symbol=soup.new_tag('span',attrs={'aria-hidden':'true','class':'mp-faq-marker'});symbol.string='+';summary.append(symbol);details.append(summary)
  content=soup.new_tag('div',attrs={'class':'mp-faq-answer'})
  if answer:
   b=BeautifulSoup(str(answer),'html.parser')
   for node in b.select('script,style,svg'):node.decompose()
   for node in b.select('*'):
    for attr in list(node.attrs):
     if attr not in ['href','src','alt','title','colspan','rowspan','target','rel']:del node[attr]
   for child in list(b.contents):content.append(child)
  details.append(content);root.append(details)
 return root
