#!/usr/bin/env python3
"""Generate buildless GitHub Pages documents from templates and versioned translations."""
from pathlib import Path
from html import escape, unescape
from html.parser import HTMLParser
import json,re
ROOT=Path(__file__).resolve().parents[1]
CODES=['en','zh-Hans','zh-Hant','ja','ko','es','fr','pt-BR','ru','ar','id','vi','th','ms']
NAMES=['English','简体中文','繁體中文','日本語','한국어','Español','Français','Português (Brasil)','Русский','العربية','Bahasa Indonesia','Tiếng Việt','ไทย','Bahasa Melayu']
NEW=CODES[2:]
TABLE={}
for line in (ROOT/'i18n/site.tsv').read_text().splitlines():
 row=line.split('\t')
 assert len(row)==13,(row[0],len(row))
 TABLE[row[0]]=dict(zip(NEW,row[1:]))
APP=json.loads((ROOT/'i18n/shared.json').read_text())
# Reuse the hand-written Chinese originals, not a new machine translation.
import sys
sys.path.insert(0, str(ROOT/'scripts'))
from strings import Texts
for en,zh in [('index.html','zh.html'),('roadmap.html','roadmap-zh.html'),('changelog.html','changelog-zh.html')]:
 a=Texts();a.feed((ROOT/'templates'/en).read_text());b=Texts();b.feed((ROOT/'templates'/zh).read_text())
 assert len(a.items)==len(b.items)
 for key,value in zip(a.items,b.items):TABLE.setdefault(key,{})['zh-Hans']=value
support_source=(ROOT/'templates/support.html').read_text()
a=Texts();a.feed(re.search(r'<section id="english".*?</section>',support_source,re.S)[0])
b=Texts();b.feed(re.search(r'<section id="zh-Hans".*?</section>',support_source,re.S)[0])
assert len(a.items)==len(b.items)
for key,value in zip(a.items,b.items):TABLE.setdefault(key,{})['zh-Hans']=value
ALIASES={
 'Unlimited title translation':'Unlimited title translations','Mark articles above as read':'Mark Articles Above as Read','Categories':'Category','Privacy':'Privacy Policy','Terms':'Terms of Use',
 'RSS / Atom feeds, reading, and iCloud sync':'Sync feeds and articles across your Mac and iPhone',
 'Full-text translation, including automatic translation':'Auto-Translate Body · Pro',
 'Local Agent tools (macOS only)':'Local Agent tools on Mac',
 'On Mac, Feedglot Pro lets local agents use the CLI to find feeds and articles and read their full text. Access starts in read-only mode. Enable editing to let agents manage subscriptions, categories, read status, and stars.':'Local agents can read subscriptions, articles, reading status and locally available content. Access is read-only by default and requires Feedglot to remain running.',
}
COMBINATIONS={
 'Explore article translation with Feedglot Pro. Choose Apple on-device translation or connect DeepSeek with your own API key.':['Title translation is always free and unlimited.','Body translation requires Feedglot Pro.','Apple Translation (On-Device)'],
 'Use Apple’s on-device translation, or bring your own API key for DeepSeek.':['Apple on-device translation','%@ API Key']
}
INVARIANT={'Feedglot 2.0 ↗','AGENT · macOS · PRO','Agent · macOS · Pro','›','中文','RSS','Atom','Feedglot','Pro','Mac','iOS','iPad','iPhone','Mac and iOS','RSS & Atom','OPML','Hello, world.','你好，世界。','Bonjour, le monde.','01 — MAC','US$0','US$5.99','↗','↔','·','© 2026 Feedglot','Feedglot Pro'}
missing=set()
def translate(text,code):
 key=unescape(text.strip())
 if not key:return text
 if code=='en':return key
 if key in INVARIANT or re.fullmatch(r'[\d.]+(?: · Build \d+)?|\d{4}-\d\d-\d\d|(?:macOS|iOS) [\d.]+',key):return key
 if key in TABLE and code in TABLE[key]:return TABLE[key][code]
 if key in APP and code in APP[key]:return APP[key][code]
 if key in ALIASES:return translate(ALIASES[key],code)
 if key in COMBINATIONS:
  return ' '.join(translate(k,code).replace('%@','DeepSeek') for k in COMBINATIONS[key])
 if key.startswith('Feedglot — A world'):return 'Feedglot — '+translate('A world of ideas.',code)+' '+translate('In your language.',code)
 if key in ['Roadmap · Feedglot','Changelog · Feedglot','Feedglot — Support']:
  return translate({'Roadmap · Feedglot':'Roadmap','Changelog · Feedglot':'Changelog','Feedglot — Support':'Feedglot Support'}[key],code)+' · Feedglot'
 if key.endswith(')') and ' (v' in key:
  base,suffix=key.rsplit(' (v',1);return translate(base,code)+' (v'+suffix
 if key.startswith('Last updated:'):
  return '2026-09-06' # retained original revision date, locale-neutral ISO format
 missing.add((code,key));return key

def filename(page,code):
 if page=='home':return 'index.html' if code=='en' else 'zh.html' if code=='zh-Hans' else code+'.html'
 return page+('' if code=='en' else '-zh' if code=='zh-Hans' else '-'+code)+'.html'

def selector(page,code):
 links=''.join('<li><a href="'+filename(page,c)+'" lang="'+c+'" hreflang="'+c+'"'+(' aria-current="true"' if c==code else '')+'>'+n+'</a></li>' for c,n in zip(CODES,NAMES))
 return '<details class="language-picker"><summary aria-label="'+NAMES[CODES.index(code)]+'">🌐 '+NAMES[CODES.index(code)]+'</summary><ul>'+links+'</ul></details>'

class Renderer(HTMLParser):
 def __init__(self,code):super().__init__(convert_charrefs=True);self.code=code;self.out=[];self.ignore=0
 def handle_starttag(self,t,a):
  self.out.append(self.get_starttag_text())
  if t in ('script','style'):self.ignore+=1
 def handle_startendtag(self,t,a):self.out.append(self.get_starttag_text())
 def handle_endtag(self,t):
  self.out.append('</'+t+'>')
  if t in ('script','style'):self.ignore-=1
 def handle_data(self,d):
  if self.ignore or not d.strip():self.out.append(d);return
  left=d[:len(d)-len(d.lstrip())];right=d[len(d.rstrip()):]
  self.out.append(left+escape(translate(d,self.code),quote=False)+right)
 def handle_entityref(self,n):self.out.append('&'+n+';')
 def handle_charref(self,n):self.out.append('&#'+n+';')
 def handle_decl(self,d):self.out.append('<!'+d+'>')
 def handle_comment(self,d):self.out.append('<!--'+d+'-->')

def render(source,code,page):
 r=Renderer(code);r.feed(source);s=''.join(r.out)
 s=re.sub(r'<html\b[^>]*>', '<html lang="'+code+'"'+(' dir="rtl"' if code=='ar' else '')+'>',s,count=1)
 s=re.sub(r'<link rel="alternate"[^>]*>','',s)
 alternate=''.join('<link rel="alternate" hreflang="'+c+'" href="https://skyue.github.io/feedglot/'+filename(page,c)+'">' for c in CODES)
 alternate+='<link rel="alternate" hreflang="x-default" href="https://skyue.github.io/feedglot/'+filename(page,'en')+'">'
 s=s.replace('</head>',alternate+'<link rel="canonical" href="https://skyue.github.io/feedglot/'+filename(page,code)+'"></head>')
 s=re.sub(r'<a class="language-switch".*?</a>',selector(page,code),s,flags=re.S)
 # Internal links keep the chosen language, including links from the brand/footer.
 for old,p in [('changelog.html','changelog'),('roadmap.html','roadmap'),('support.html','support'),('changelog-zh.html','changelog'),('roadmap-zh.html','roadmap')]:
  s=re.sub(r'href="'+re.escape(old)+r'(?:#(?:english|zh-Hans))?"','href="'+filename(p,code)+'"',s)
 s=s.replace('href="./#experience"','href="'+filename('home',code)+'#experience"').replace('href="./"','href="'+filename('home',code)+'"').replace('href="zh.html"','href="'+filename('home',code)+'"')
 if page!='home':s=s.replace('href="#experience"','href="'+filename('home',code)+'#experience"')
 if page=='home':
  s=s.replace('href="changelog.html#v2"', 'href="'+filename('changelog',code)+'#v2"')
 # Restore selector targets after the generic link rewrite.
 s=re.sub(r'<details class="language-picker">.*?</details>',selector(page,code),s,flags=re.S)
 # Do not force Chinese App Store region for international visitors.
 s=s.replace('https://apps.apple.com/cn/app/id','https://apps.apple.com/app/id')
 # Explicitly mark original legal text language; no unreviewed legal translations.
 s=re.sub(r'href="legal.html#(privacy|terms)"',lambda m:'href="legal.html#'+m[1]+('" lang="zh-Hans"' if code=='zh-Hans' else '" lang="en"'),s)
 if code not in ['en','zh-Hans']:
  s=re.sub(r'aria-label="(?:Main navigation|Page navigation)"','aria-label="Feedglot"',s)
  s=re.sub(r'alt="[^"]*"',lambda m:'alt="Feedglot"' if m[0]!='alt=""' else m[0],s)
  s=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+escape(translate('Feedglot brings your RSS feeds and article translation into one calm place.',code),quote=True)+'">',s)
  s=re.sub(r'(<(?:h2|span)\b[^>]*?) lang="en"', r'\1', s)
 if page=='home':
  desc=escape(translate('Follow RSS feeds, save web articles and read them later with bilingual translation.',code),quote=True)
  title=escape({'en':'Feedglot – Bilingual RSS Reader, Read Later & Web Clipper','zh-Hans':'Feedglot - 支持沉浸式翻译的 RSS 阅读器与稍后阅读工具'}.get(code,'Feedglot · RSS · '+translate('My Collection',code)+' · '+translate('Read Later',code)))
  url='https://skyue.github.io/feedglot/'
  s=re.sub('<title>.*?</title>',f'<title>{title}</title>',s)
  s=re.sub('<meta name="description" content="[^"]*">',f'<meta name="description" content="{desc}">',s)
  meta={'title':title,'description':desc,'type':'website','url':url+filename(page,code),'image':url+'assets/mac.jpg'}
  s=s.replace('</head>',''.join(f'<meta property="og:{k}" content="{v}">' for k,v in meta.items())+'</head>')
 return '\n'.join(line.rstrip() for line in s.splitlines())+'\n'

def main():
 for page,en,zh in [('home','index.html','zh.html'),('roadmap','roadmap.html','roadmap-zh.html'),('changelog','changelog.html','changelog-zh.html')]:
  for c in CODES:
   source=(ROOT/'templates'/en).read_text()
   (ROOT/filename(page,c)).write_text(render(source,c,page))
 # Support gets the shared visual shell; English and Chinese originals are retained in templates.
 support=(ROOT/'templates/support.html').read_text()
 home=(ROOT/'templates/index.html').read_text();header=re.search(r'<header>.*?</header>',home,re.S)[0];footer=re.search(r'<footer>.*?</footer>',home,re.S)[0]
 for c in CODES:
  id='english'
  section=re.search(r'<section id="'+id+r'".*?</section>',support,re.S)[0].replace('class="card"','class="notes-card"')
  section=re.sub(r' lang="[^"]+"','',section)
  raw='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Feedglot — Support</title><link rel="icon" href="assets/icon.png"><link rel="stylesheet" href="style.css"></head><body>'+header+'<main class="notes">'+section+'</main>'+footer+'</body></html>'
  r=render(raw,c,'support')
  if c=='en':
   r=r.replace('</body>', '<p class="notes"><a id="zh-Hans" href="support-zh.html">简体中文</a></p><script>if(location.hash==="#zh-Hans")location.replace("support-zh.html");</script></body>')
  (ROOT/filename('support',c)).write_text(r)
 if missing:raise SystemExit('Missing translations:\n'+'\n'.join(str(x) for x in sorted(missing)))
 print('Generated 56 localized pages.')
if __name__=='__main__':main()
