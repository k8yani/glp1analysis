"""Shared public navigation and localized community landing pages."""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
def render():
    with (ROOT/'languages.csv').open(encoding='utf8') as f:
        words = {r['key']:r for r in csv.DictReader(f,delimiter='|')}
    def t(key):
        return f'<span data-word="{key}">{words[key]["en"]}</span>'
    def link(key,slug):
        return f'<a href="{slug}.html">{t(key)}</a>'
    def controls():
        return '<div class="languages" role="group" aria-label="Language">'+''.join(
            f'<button type="button" lang="{lang}" data-lang="{lang}">{label}</button>'
            for lang,label in [('en','English'),('ar','العربية'),('ur','اردو'),('bn','বাংলা')])+'</div>'
    nav = ''.join(link(k,k if k!='home' else 'index') for k in ('home','community','research','topics','methods','about'))
    tools = f'''<div class="sis-tools">{controls()}<button id="large" aria-pressed="false">{t('large')}</button>
    <button id="ask-open">{t('ask')}</button></div>
    <div id="language-note" hidden>{t('notice')} <button id="translate">{t('translate')}</button><output id="progress"></output></div>'''
    dialog = f'''<dialog id="welcome" aria-labelledby="greeting">
    {controls()}<h2 id="greeting" tabindex="-1" autofocus>{t('welcome')}</h2><p>{t('intro')}</p>
    <div class="paths">{link('community','community')}{link('research','research')}</div>
    <label for="general">{t('ask')}</label><textarea autocomplete="off" spellcheck="false" dir="auto" rows="2" maxlength="500" id="general" aria-describedby="privacy"></textarea>
    <p id="privacy">{t('preview')}</p><div role="status" id="process" hidden>{t('review')}</div>
    <div class="paths"><button id="preview">{t('explain')}</button><button id="continue">{t('close')}</button></div></dialog>'''
    cards = ''.join(f'<article><h3>{link(key,slug)}</h3><p>{t(desc)}</p></article>'
        for key,slug,desc in [('thyroid','levothyroxine','medicine'),('fast','ramadan-guide','visit'),('heart','south-asian-guide','screen')])
    status = f'<div class="review-note">{t("status")}</div>'
    base=Path('index.html').read_text(encoding='utf8')
    before,rest=base.split('<main>')
    legacy=rest.split('</script>')[0]+'</script>'
    after=rest.split('</main>')[1]
    search=re.search(r'<form .*?</form>',rest).group()
    for slug,key in [('index','headline'),('community','community')]:
        header=before.replace('Health research library',words[key]['en'])
        body=f'''<div class="banner"><div class="wrap"><h1>{t(key)}</h1><p>{t("intro")}</p>{search}</div></div>
        <div class="wrap sis-guides"><h2>{t("community")}</h2>{status}<div class="tiles">{cards}</div>
        <div class="paths"><button id="community-question">{t("ask")}</button>{link("research","research")}</div></div>'''
        Path(slug+'.html').write_text(header+'<main>'+(legacy if slug=='index' else '')+body+'</main>'+after,encoding='utf8')
    script=(ROOT/'community.js').read_text(encoding='utf8').replace('LANGUAGE_DATA',json.dumps(words,ensure_ascii=False))
    css=(ROOT/'community.css').read_text(encoding='utf8')
    for p in Path('.').glob('*.html'):
        if p.name.startswith('google'): continue
        s=p.read_text(encoding='utf8')
        if p.stem=='research':
            s=re.sub('<!--thyroid-->.*?<!--endthyroid-->','',s,flags=re.S)
            s=s.replace('<h1>Research library</h1>',f'<h1>{t("research")}</h1>')
        if p.stem=='search':
            entries=[[slug+'.html',words[k]['en'],words['status']['en'],' '.join(words[k].values())] for k,slug in [('thyroid','levothyroxine'),('fast','ramadan-guide'),('heart','south-asian-guide'),('glp','glp1')]]
            s=s.replace('const records=[','const records=['+json.dumps(entries)[1:-1]+',').replace('const matches=records.filter','const matches=records.slice( words.some(w=>/[^a-z0-9-]/i.test(w)) ? 0 : 4 ).filter')
        if 'class="bar"' in s:
            s=re.sub(r'(<div class="bar"[^>]*><div class="wrap">).*?</div>',r'\g<1>'+nav+'</div>',s)
            s=re.sub(r'<div class="utility">.*?</div></div>',tools,s)
        else:
            s=s.replace('<body>','<body>'+tools+'<div class="paths">'+link('home','index')+link('community','community')+link('research','research')+'</div>')
        s=s.replace('>Search</button>','>'+t('search')+'</button>').replace('placeholder="Search topics, studies, and authors"','placeholder="Search topics and medicines"')
        if p.stem not in ('index','community','about','methods','topics','search'):
            s=s.replace('<main>','<main>'+status,1)
        topic={'glp1':'glp','levothyroxine':'thyroid','ramadan':'fast','south-asian':'heart'}
        key=next((v for k,v in topic.items() if p.stem.startswith(k)),None)
        if key:
            brief=f'<div class="local-summary"><h2>{t(key)} · {t("summary")}</h2><p>{t(key+"Brief")}</p></div>'
            s=s.replace(status,status+brief,1)
        if p.stem=='research':
            for k,slug in [('glp','glp1'),('fast','ramadan'),('heart','south-asian')]:
                s=re.sub(f'<h3><a href="{slug}.html">[^<]+</a></h3>',f'<h3>{link(k,slug)}</h3>',s)
        s=s.replace('</head>','<style>'+css+'</style></head>',1).replace('</body>',dialog+'<script>'+script+'</script></body>')
        p.write_text(s,encoding='utf8')
