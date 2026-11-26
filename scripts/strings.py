from html.parser import HTMLParser
from pathlib import Path
import json
class Texts(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.items=[];self.ignore=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.ignore+=1
 def handle_endtag(self,t):
  if t in ('script','style'):self.ignore-=1
 def handle_data(self,d):
  if d.strip() and not self.ignore:self.items.append(d.strip())
if __name__=='__main__':
 for f in ['index.html','roadmap.html','changelog.html','support.html']:
  p=Texts();p.feed(Path(f).read_text());print(f,len(p.items));Path('/tmp/site-'+f+'.json').write_text(json.dumps(p.items,ensure_ascii=False,indent=2))
