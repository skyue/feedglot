#!/usr/bin/env python3
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from build import CODES,filename,NAMES
ROOT=Path(__file__).resolve().parents[1]
class Inspect(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.ids=set();self.lang=None;self.direction=None;self.hreflangs=[];self.selector_links=[];self.in_selector=False
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='html':self.lang=a.get('lang');self.direction=a.get('dir')
  if 'id'in a:self.ids.add(a['id'])
  if tag=='details' and a.get('class')=='language-picker':self.in_selector=True
  if tag=='a' and self.in_selector:self.selector_links.append(a.get('href'))
  if tag=='link' and a.get('rel')=='alternate':self.hreflangs.append(a.get('hreflang'))
  for k in ['href','src']:
   if a.get(k):self.links.append(a[k])
 def handle_endtag(self,tag):
  if tag=='details':self.in_selector=False
errors=[]
for page in ['home','roadmap','changelog','support']:
 for code in CODES:
  path=ROOT/filename(page,code);s=path.read_text();p=Inspect();p.feed(s)
  if p.lang!=code:errors.append(f'{path.name}: wrong html language')
  if code=='ar' and p.direction!='rtl':errors.append(f'{path.name}: missing RTL')
  if len(p.selector_links)!=14 or set(p.selector_links)!={filename(page,c) for c in CODES}:errors.append(f'{path.name}: language switching loses context')
  if not set(CODES+['x-default']).issubset(p.hreflangs):errors.append(f'{path.name}: missing alternates')
  for link in p.links:
   u=urlsplit(link)
   if u.scheme or u.netloc:continue
   target=path if not u.path else ROOT/unquote(u.path)
   if not target.exists():errors.append(f'{path.name}: broken link {link}')
   elif u.fragment and target.suffix=='.html':
    q=Inspect();q.feed(target.read_text())
    if u.fragment not in q.ids:errors.append(f'{path.name}: missing anchor {link}')
  if page=='home':
   if s.count('<article>')!=4 or 'href="'+filename('changelog',code)+'#v2"' not in s or 'property="og:image"' not in s:errors.append(f'{path.name}: incomplete 2.0 home')
  if page=='changelog':
   if '2.0.0 · Build 132' not in s or '1.3.2 · Build 116' not in s:errors.append(f'{path.name}: release missing')
   if s.count('notes-card')!=(ROOT/'templates/changelog.html').read_text().count('notes-card'):errors.append(f'{path.name}: historical releases missing')
if errors:raise SystemExit('\n'.join(errors))
print('PASS: 56 pages, 14 languages, RTL, page-preserving language menus, SEO alternates, local links/anchors, and complete release history.')
