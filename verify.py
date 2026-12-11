"""Sanity checks for static files. Run after python build.py."""
import json, re
from html.parser import HTMLParser
from pathlib import Path

root=Path(__file__).resolve().parent
D=root
data=json.loads((root/'content.json').read_text(encoding='utf-8'))
class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.targets=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids, 'Duplicate ID '+a['id']
            self.ids.add(a['id'])
        for attr in ('href','src'):
            if a.get(attr):
                self.targets.append(a[attr])
doc=Check()
html=(D/'index.html').read_text(encoding='utf-8')
doc.feed(html)
doc.close()
for link in doc.targets:
    if link.startswith('#'):
        assert link[1:] in doc.ids,link
    elif not link.startswith(('https://','mailto:')):
        assert (D/link).is_file(),link
for font in re.findall(r'url\(([^)]+)\)',(D/'assets/style.css').read_text(encoding='utf-8')):
    assert (D/'assets'/font).is_file(),font
bibs=(D/'publications.bib').read_text(encoding='utf-8')
for p in data['papers']:
    assert p['id'] in doc.ids
    bib=(D/'bib'/(p['id']+'.bib')).read_text(encoding='utf-8')
    assert bib in bibs and p['title'] in bib
assert (D/'Lingyun-Chen-CV.pdf').read_bytes().startswith(b'%PDF-')
print('All site links, font paths and BibTeX entries checked locally. Remote URLs not requested.')
