"""Build an offline article, manuscript, poster and reproducibility archive."""
from pathlib import Path
import html, re, zipfile, json
from research.glp1.analysis import calculate
ROOT = Path(__file__).resolve().parent
GLP = ROOT / "research/glp1"
COMMUNITY = ROOT / "research/community"
DOCS = ROOT / "docs"
import os, shutil, argparse
rows = calculate()
read = lambda f: Path(f).read_text(encoding='utf8').strip()
chapters = [s.splitlines() for s in read(GLP/'report.txt').split('\n\n')]
refs = [s.split('|') for s in read(GLP/'sources.txt').splitlines()]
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
    page=read(ROOT/'website/template.html')
    for key,value in data.items():
        page=page.replace('@@'+key+'@@',value)
    from website.library_site import render
    render(page,chapters,refs,ids,nav)

def main():
    import subprocess, sys
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html-only', action='store_true', help='Retain existing PDFs, refresh analysis, HTML and download archives with the standard library.')
    args = parser.parse_args()
    DOCS.mkdir(exist_ok=True)
    for script in (GLP/'analysis.py', COMMUNITY/'community_analysis.py'):
        subprocess.run([sys.executable, str(script)], check=True)
    static_assets = [GLP/'select.csv', GLP/'results.csv', COMMUNITY/'community.csv', COMMUNITY/'community_analysis.py']
    static_assets.extend(ROOT/'website'/name for name in ('site.css', 'favicon.svg', 'favicon.png', 'og-default.png', 'og-glp1.png', 'og-ramadan.png', 'og-south-asian.png', 'og-levothyroxine.png'))
    for src in static_assets:
        shutil.copyfile(src, DOCS/src.name)
    os.chdir(DOCS)
    article()
    from research.community import community
    community.render()
    from guides.levothyroxine import thyroid
    thyroid.render()
    from website import seo
    seo.render(DOCS)
    if not args.html_only:
        from research.glp1.figures import publish
        publish(chapters,refs,rows,citation)
    for file in ('manuscript.pdf', 'poster.pdf'):
        if not (DOCS/file).is_file():
            raise FileNotFoundError(f'{file} missing; run the full build or restore the published PDF.')
    # Deliberately include only published sources; local review drafts stay outside the archive.
    sources = [ROOT/f for f in ('build.py','requirements.txt','README.md','.gitignore','docs/CNAME','docs/.nojekyll','docs/README.md','guides/README.md','research/README.md','docs/manuscript.pdf','docs/poster.pdf')]
    for directory in (GLP, COMMUNITY, ROOT/'website', ROOT/'guides/levothyroxine'):
        sources.extend(f for f in directory.iterdir() if f.suffix in ('.py','.txt','.csv','.html','.css','.md','.svg','.png') and f.is_file())
    with zipfile.ZipFile(DOCS/'source.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for f in sorted(sources):
            archive.write(f,f.relative_to(ROOT))
    with zipfile.ZipFile(DOCS/'site.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for f in sorted(DOCS.iterdir()):
            if f.is_file() and f.name not in ('site.zip','CNAME','.nojekyll'):
                archive.write(f,f.name)

if __name__=='__main__':
    main()
