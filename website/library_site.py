"""Generate accessible static library pages and an offline search index."""
import json,html
from pathlib import Path

def render(article,chapters,refs,ids,nav):
    contact='<a href="mailto:admin@scienceinservice.com">admin@scienceinservice.com</a> · <a href="https://www.linkedin.com/in/mohammadkiyani/">LinkedIn ↗</a>'
    links={'index':'Home','research':'Research library','topics':'Health topics','methods':'Research methods','about':'About'}
    form='<form role="search" action="search.html"><input type="search" name="q" aria-label="Search Science in Service" placeholder="Search topics, studies, and authors"><button>Search</button></form>'
    def head(key):
        menu=''.join('<a '+('aria-current="page" ' if name==key else '')+f'href="{name}.html">{title}</a>' for name,title in links.items())
        return f'''<a class="skip" href="#content">Skip to content</a><div role="banner"><div class="utility"><div class="wrap">Independent health research <a href="about.html#contact">Contact</a></div></div>
        <div class="mast wrap"><a class="brand" href="index.html"><svg width="47" height="46" viewBox="0 0 48 46" aria-hidden="true"><path fill="#00699b" d="M2 9Q14 7 23 15V43Q14 36 2 37Z"/><path fill="#008477" d="M46 9Q34 7 25 15V43Q34 36 46 37Z"/><circle fill="#163e67" cx="24" cy="6" r="5"/></svg>Science in Service</a>{form if key not in ['index','search'] else ''}</div></div>
        <div class="bar" role="navigation" aria-label="Primary"><div class="wrap">{menu}</div></div><div id="content"></div>'''
    foot=f'<div class="bottom" role="contentinfo"><div class="wrap"><strong>Science in Service</strong><div>Mohammad Kiyani · {contact}</div><a href="#">Back to top ↑</a></div></div>'
    def write(key,title,body):
        Path(key+'.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | Science in Service</title><link rel="stylesheet" href="site.css"></head><body>{head(key)}<main>{body}</main>{foot}</body></html>',encoding='utf8')
    Path('glp1.html').write_text(article.replace('@@header@@',head('research')+'<nav aria-label="In this study">'+nav+'<a href="#references">Sources</a></nav>').replace('@@footer@@',foot),encoding='utf8')
    def listing(url,title,desc):
        return f'<div class="entry"><h3><a href="{url}">{html.escape(title)}</a></h3><p>{html.escape(desc)}</p></div>'
    study=listing('glp1.html','GLP-1 medicines and treatment decisions','Compare cardiovascular benefits, side effects and reasons people stopped treatment. Explore the SELECT safety analysis alongside patient reports and Islamic perspectives.')
    entries=[('glp1.html','GLP-1 medicines and treatment decisions','Mohammad Kiyani • Semaglutide, liraglutide and tirzepatide.','Ozempic Wegovy Mounjaro Zepbound obesity GLP1')]
    for chapter,key in zip(chapters,ids):
        desc=next(s for s in chapter[1:] if len(s)>70)
        entries.append(('glp1.html#'+key,chapter[0],desc.split('. ')[0]+'.',' '.join(chapter)))
    entries += [('glp1.html#ref'+str(i),name,'Reference in the GLP-1 review','') for i,(name,_) in enumerate(refs,1)]
    pages=[('research.html','Research library','Read the working paper and download the poster, data and code.'),('topics.html','Health topics','Browse heart health, diabetes, weight management and medication safety.'),('methods.html','Research methods','Learn how to read study results and reproduce the statistical analysis.'),('about.html','About Science in Service','Contact Mohammad Kiyani, suggest a topic or report a correction.')]
    entries += [(*p,'') for p in pages]
    legacy='<script>if(/^#(trial|question|response|safety|methods|islam|project|references|explore|ref[0-9]+)$/.test(location.hash))location.replace("glp1.html"+location.hash)</script>'
    motif=''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#7ad8db" opacity=".45"/>' for x,y,r in [(100,80,7),(210,20,11),(300,94,9),(420,54,16),(490,155,8),(367,220,14),(220,196,8),(116,276,14),(473,310,18)])
    write('index','Health research library',legacy+f'''<div class="banner"><svg viewBox="0 0 540 340" aria-hidden="true"><path stroke="#78c8d2" opacity=".4" stroke-width="2" fill="none" d="M0 0L100 80 210 20 300 94 420 54 490 155 367 220 220 196 116 276 0 215M100 80L220 196 300 94 367 220 473 310 490 155 540 137M420 54L367 220 280 340M116 276L154 340"/>{motif}</svg><div class="wrap"><h1>Health research for everyone</h1><p>Find plain-language explanations of clinical studies and explore the data behind them.</p>{form}<div>Popular searches &nbsp; <a href="search.html?q=semaglutide">Semaglutide</a> &nbsp; <a href="search.html?q=side+effects">Side effects</a> &nbsp; <a href="search.html?q=Islam">Islam</a></div></div></div>
    <div class="wrap duo"><div><div class="tag">Featured research</div>{study}<a class="cta" href="glp1.html">Read the review →</a></div><div class="resources"><h2>Explore the library</h2>{''.join(f'<a href="{u}">{t} <span>→</span></a>' for u,t,_ in pages)}</div></div>
    <div class="pale"><div class="wrap"><h2>Resources for readers</h2><div class="tiles">{listing('glp1.html#explore','Compare trial outcomes','See how many people in each group experienced an outcome.')}{listing('methods.html','Read the evidence','Understand risk, uncertainty and study limitations.')}{listing('glp1.html#islam','Faith and health','Read Islamic scholarship on treatment and fasting.')}</div></div></div>''')
    def inner(k,body):
        title=links[k]
        write(k,title,f'<div class="wrap inner"><a href="index.html">Home</a> / {title}<h1>{title}</h1>{body}</div>')
    inner('research','<div class="tag">Working paper · 14 December 2026</div>'+study+'<p>Mohammad Kiyani · Narrative review and secondary analysis</p><h2>Downloads</h2>'+''.join(listing(*p) for p in [('manuscript.pdf','Manuscript (PDF)','Full review, methods, results and references.'),('poster.pdf','Scientific poster (PDF)','Digestive events and treatment discontinuation.'),('glp1.html#project','Data and source code','Download the trial counts, results and Python project.')]))
    inner('topics','<p>Choose a topic to open the relevant section of the GLP-1 review.</p>'+''.join(listing('glp1.html#'+k,t,d) for k,t,d in [('trial','Heart health','Cardiovascular outcomes in people with established disease.'),('response','Diabetes and weight management','Changes in blood sugar, weight and everyday function.'),('safety','Medication safety','Common symptoms, rare events and treatment withdrawal.'),('question','Digestive health','Gastrointestinal symptoms and reasons for stopping.'),('islam','Islam and medicine','Scholarly guidance on treatment and Ramadan.')]))
    inner('methods','''<h2>From published results to a public explanation</h2><p>The GLP-1 review brings together selected studies. A narrative review can connect different questions, but the selection may leave out relevant studies.</p><h2>Reading a comparison</h2><p>Start with who took part, what the comparison group received and how long the trial lasted. A difference of 15 per 1,000 means the observed proportions differed by 1.5 percentage points. A hazard ratio instead compares event rates over time among those still at risk.</p><h2>Reading uncertainty</h2><p>A confidence interval describes the precision of an estimate. When a difference interval includes zero, the data are compatible with no difference and with other values in that interval.</p><h2>Reproducing the results</h2><p>The Python code checks eight published safety tests before exploring treatment discontinuation. Group totals cannot reproduce a model that requires each person’s event time.</p><a href="glp1.html#methods">Study methods and limitations</a> · <a href="glp1.html#project">Download data and code</a>''')
    inner('about',f'''<h2>About Science in Service</h2><p>Science in Service helps people in the community read medical research, compare outcomes and follow claims back to their sources. The first review also explores how Islamic scholars approach medical treatment.</p><h2 id="contact">Mohammad Kiyani</h2><p>Author and project lead</p><p>{contact}</p><p>For corrections, include the page, passage and supporting source. Topic suggestions and research collaboration inquiries are welcome. Please keep personal medical information out of email.</p><h2>Editorial disclosure</h2><p>This independent educational project uses AI-assisted writing and analysis. The first working paper has not undergone external review. Consult a qualified clinician or scholar for individual guidance.</p>''')
    write('search','Search','''<div class="wrap inner"><h1>Search the library</h1>'''+form+'''<h2 id="count" aria-live="polite"></h2><div id="hits"></div></div><script>
const records='''+json.dumps(entries).replace('<','\\u003c')+''';
const input=document.querySelector('main input'),hits=document.querySelector('#hits');
input.value=new URLSearchParams(location.search).get('q')||'';
function norm(s){return s.toLowerCase().replace(/[-‑]/g,'').trim()}
function show(){
const words=norm(input.value).split(/\\s+/);
const matches=records.filter(r=>words.every(w=>norm(r.slice(1).join(' ')).includes(w)));
document.querySelector('#count').textContent=matches.length?matches.length+' result'+(matches.length===1?'':'s'):'No matches. Try a drug name or a broader topic.';
hits.replaceChildren();
for(const [url,title,desc] of matches){const a=document.createElement('a'),p=document.createElement('p');a.href=url;a.textContent=title;p.textContent=desc;hits.append(a,p)}
}input.addEventListener('input',show);show()</script>''')
