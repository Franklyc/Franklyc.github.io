"""Build the static homepage and its publication downloads from content.json."""
from pathlib import Path
from html import escape as h
from string import Template
from src.icons import icons as I
from src.cv import make_cv
import json, re, os
os.chdir(Path(__file__).resolve().parent)
D=Path(".")
(D/'bib').mkdir(exist_ok=True)
data=json.loads(Path('content.json').read_text(encoding='utf-8'))
def write(name,s):
    (D/name).write_text(s,encoding='utf-8')
def cite(p):
    kind='article' if 'journal' in p['bib'] else 'inproceedings'
    authors=' and '.join(', '.join(reversed(a.rsplit(' ',1))) for a in p['authors'])
    fields={'title': '{'+p['title']+'}', 'author':authors, 'year':p['year'], **p['bib'], 'url':p['url']}
    return '@'+kind+'{'+p['id']+',\n'+',\n'.join(f'  {key} = {{{val}}}' for key,val in fields.items())+'\n}\n'
def link(url,icon,txt,cl=''):
    assert url.startswith('https://'),url
    return f'<a class="{cl}" href="{h(url)}">{I[icon]}{h(txt)}</a>'
def render(p):
    key=p['id']
    assert re.fullmatch('[a-z0-9-]+',key)
    authors=', '.join(f"<strong>{h(n)}</strong>" if n==data['name'] else h(n) for n in p['authors'])
    fmt=h(p.get('format',''))
    flag=I['star'] if fmt=='Spotlight' else ''
    byline=f'<div class="byline"><span class="venue">{h(p["venue"])} {p["year"]}</span><span class="format">{flag}{fmt}</span></div>'
    pic=p.get('figure')
    if pic:
        assert (D/'assets'/pic).is_file()
        art=f'<img src="assets/{h(pic)}" width="256" height="184" alt="">'
    else: art,byline=byline,''
    pdf=link(p['pdf'],'pdf','PDF') if p.get('pdf') else ''
    target=link(p['url'],'link',p['label'])
    code=link(p['code'],'git','Code') if p.get('code') else ''
    bib=cite(p)
    write('bib/'+key+'.bib',bib)
    extra='' if p.get('selected') else ' data-extra'
    cls='paper' if pic else 'paper compact'
    return f"""
    <article class="{cls}" id="{key}"{extra}>
      {art}
      <div>{byline}
        <h3><a href="{h(p.get('pdf') or p['url'])}">{h(p['title'])}</a></h3>
        <p class="authors">{authors}</p>
        <p class="summary">{h(p.get('summary',''))}</p>
        <div class="resources">{pdf}{target}{code}<a class="cite" href="bib/{key}.bib">{I['bibtex']}BibTeX</a></div>
        <template>{h(bib)}</template>
      </div>
    </article>"""
def project(p):
    return f"""<article class="project"><h3><a href="{h(p['url'])}">{h(p['title'])}</a></h3><p>{h(p['description'])}</p>{link(p['url'],'git','View on GitHub','repo')}</article>"""
papers=data['papers']
assert len({p['id'] for p in papers})==len(papers)
assert any(p.get('selected') for p in papers)
values={k:h(v) for k,v in data.items() if isinstance(v,str)}
page=Template(Path('src/page.html').read_text(encoding='utf-8'))
person = {"@context":"https://schema.org", "@type":"Person", "name":data["name"],
          "alternateName":data["chinese"], "email":data["email"],"jobTitle":data["role"],
          "affiliation":{"@type":"CollegeOrUniversity","name":data["school"], "url":data["school_url"]},
          "sameAs":[data['github'], data['linkedin']]}
schema = json.dumps(person,ensure_ascii=False).replace('<',r'\u003c')
write('index.html',page.substitute(**values,**I,person=schema,papers=''.join(map(render,papers)),total=len(papers),projects=''.join(map(project,data['projects']))))
write('publications.bib','\n'.join(map(cite,papers)))
write('.nojekyll','')
make_cv(data,D/'Lingyun-Chen-CV.pdf')
print('Built',len(papers),'papers and',len(data['projects']),'projects in the Pages root')
