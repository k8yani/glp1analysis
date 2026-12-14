"""Build an offline article, manuscript, poster and reproducibility archive."""
from pathlib import Path
import html, re, zipfile, json
from analysis import calculate, ROOT
import os
os.chdir(ROOT)
rows = calculate()
read = lambda f: Path(f).read_text(encoding='utf8').strip()
chapters = [s.splitlines() for s in read('report.txt').split('\n\n')]
refs = [s.split('|') for s in read('sources.txt').splitlines()]
ids = ['trial','question','response','safety','methods','islam']
labels = ['Trial','Analysis','Response','Safety','Methods','Islam']
title = 'GLP-1 medicines: benefits, safety and treatment decisions'
citation = 'Kiyani M. Science in Service. '+title+'. Research brief 001, version 1.1.0. December 14, 2026. Independent working paper.'
def paragraphs(lines):
    out = ''
    for s in lines:
        tag = 'h3' if len(s)<70 else 'p'
        out += f'<{tag}>'+re.sub(r'\[(\d+)\]',r'<sup><a href="#ref\1">[\1]</a></sup>',html.escape(s))+f'</{tag}>'
    return out

def table():
    t = '<div class="scroll" tabindex="0"><table><caption>SELECT trial · People with each outcome</caption><thead><tr><th>Outcome</th><th>Drug / 8,803</th><th>Placebo / 8,801</th><th>Difference per 1,000 (95% CI)</th><th>Fisher p</th></tr></thead><tbody>'
    for r in rows:
        p = r['fisher_p']
        val = '—' if p=='' else ('&lt;0.001' if p<.001 else f'{p:.4f}')
        t+=f"""<tr><th>{r['outcome']}</th><td>{r['drug']}</td><td>{r['placebo']}</td><td>{r['per1000']:+.1f} ({r['lower']:+.1f} to {r['upper']:+.1f})</td><td>{val}</td></tr>"""
    return t+'</tbody></table></div><small>— No Fisher test for time-to-event or derived rows. The last row is calculated by subtraction. Outcomes overlap.</small>'

def article():
    nav=''.join(f'<a href="#{i}">{label}</a>' for i,label in zip(ids,labels))
    body=''
    for j, lines in enumerate(chapters):
        more = ''
        if j==1:
            more = '<details><summary>All counts, intervals and tests</summary>'+table()+'</details>'
        body+=f'<section id="{ids[j]}"><aside>{labels[j]}</aside><article><h2>{lines[0]}</h2>{paragraphs(lines[1:])}{more}</article></section>'
    sources=''.join(f'<li id="ref{i}"><a href="{href}">{name}</a></li>' for i,(name,href) in enumerate(refs,1))
    chart=''
    for j in (0,2,3,4,10):
        r=rows[j]
        chart+=f"""<div class="point"><span>{r['outcome']}</span><div class="axis"><i style="left:{(r['lower']+50)/1.5}%;width:{(r['upper']-r['lower'])/1.5}%;color:{'#076b63' if r['per1000']<0 else '#b24927'}"><b style="left:{100*(r['per1000']-r['lower'])/(r['upper']-r['lower'])}%"></b></i></div><strong>{r['per1000']:+.1f}</strong></div>"""
    options=''.join(f'<option value="{i}">{r["outcome"]}</option>' for i,r in enumerate(rows))
    data={'nav':nav,'body':body,'sources':sources,'chart':chart,'options':options,'data':json.dumps(rows),'citation':citation,'title':title}
    page=read('template.html')
    for key,value in data.items():
        page=page.replace('@@'+key+'@@',value)
    from library_site import render
    render(page,chapters,refs,ids,nav)

if __name__=='__main__':
    import subprocess,sys
    subprocess.run([sys.executable,'analysis.py'],check=True)
    subprocess.run([sys.executable,"community_analysis.py"],check=True)
    article()
    import community
    community.render()
    import thyroid
    thyroid.render()
    from figures import publish
    publish(chapters,refs,rows,citation)
    files='thyroid.py community.py community_analysis.py community.csv analysis.py test_analysis.py build.py figures.py requirements.txt README.md report.txt sources.txt select.csv results.csv template.html library_site.py site.css'.split()
    with zipfile.ZipFile('source.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for f in files:
            archive.write(f)

    with zipfile.ZipFile('site.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for f in sorted(Path('.').glob('*.html'))+list(map(Path,'community_analysis.py community.csv site.css manuscript.pdf poster.pdf select.csv results.csv source.zip'.split())):
            if f.name!='template.html':
                archive.write(f)

