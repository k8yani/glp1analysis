"""Build the medication guide after community.render()."""
from pathlib import Path
import json,re
def render():
    read=lambda name:Path(name+'.html').read_text(encoding='utf8')
    save=lambda name,s:Path(name+'.html').write_text(s,encoding='utf8')
    title='Levothyroxine for an underactive thyroid'
    desc='Learn what the pill replaces, why breakfast timing matters and how blood tests help check the dose.'
    body="""<div class="wrap inner">
<a href="research.html">Research library</a> / Medicine guides
<h1>Levothyroxine for an underactive thyroid</h1>
<p><small>Student-led education · 14 December 2026 · AI-assisted · No independent clinical review</small></p>
<section class="resources" aria-labelledby="short"><h2 id="short">The short answer</h2>
<p>Your thyroid is a small gland in your neck. It makes a hormone, a chemical message that helps your body use energy, stay warm and keep your heart beating at the right pace.</p>
<p>When your thyroid makes too little, you may feel tired, cold or constipated. <strong>Levothyroxine replaces the hormone you’re missing.</strong> It can take several weeks to feel better.</p>
<p>Take it the same way each day. Food and some vitamins can change how much medicine gets into your body. A blood test helps your care team check the dose. If you feel better, the pill may be doing its job. Talk with your prescriber before changing or stopping it. <a style="display:inline" href="#s1">[1]</a> <a style="display:inline" href="#s2">[2]</a></p></section>
<p style="margin-top:24px">Questions from my mother about her thyroid medication prompted this guide. One question helps explain the treatment. <strong>If my blood test is normal, why do I still need the pill?</strong></p>
<p><a href="#routine">Daily routine</a> · <a href="#biology">How it works</a> · <a href="#labs">Blood tests</a> · <a href="#safety">Safety</a> · <a href="#sources">Sources</a></p>
<h2 id="routine">Taking a tablet each morning</h2>
<p>These directions cover standard levothyroxine tablets for adults. Follow your prescription and check the instructions for your specific product, especially if you use a liquid or capsule. <a href="#s1">[1]</a> <a href="#s3">[3]</a></p>
<ol><li><strong>On waking</strong>, take the tablet with a full glass of plain water on an empty stomach.</li>
<li><strong>Wait 30 to 60 minutes</strong> before breakfast. Take the tablet with water instead of coffee.</li>
<li><strong>Keep calcium and iron supplements at least four hours away</strong> on either side. Check multivitamin labels too.</li></ol>
<p>For example, a tablet at 7 a.m. could be followed by breakfast at 8 a.m. and an iron supplement at noon. Ask a pharmacist to help fit your other medicines into your schedule. Some antacids and acid-reducing medicines can also affect absorption. <a href="#s3">[3]</a></p>
<h2 id="biology">How thyroid hormone works</h2>
<p>An underactive thyroid is called <strong>hypothyroidism</strong>. One cause is Hashimoto’s disease, in which the immune system damages the gland. Surgery or radiation can also reduce the amount of hormone the thyroid makes. Many people need long-term replacement. Some forms of thyroid inflammation are temporary. <a href="#s2">[2]</a></p>
<p>Levothyroxine is a manufactured version of thyroxine, or <strong>T4</strong>. Synthroid is one brand. After the small intestine absorbs the medicine, tissues convert some T4 into <strong>T3</strong>, the more active form. T3 binds to receptors inside cells that help control which genes are active. This changes how cells use energy and helps explain why thyroid hormone affects so many parts of the body. <a href="#s3">[3, section 12]</a></p>
<h2 id="labs">What a normal blood test means</h2>
<p>The pituitary gland at the base of the brain sends a signal called <strong>TSH</strong> to ask the thyroid to make hormone. When the thyroid itself is underactive, TSH usually rises. As replacement restores hormone levels, that signal usually falls. <strong>A normal result while taking the medicine can mean the dose is working.</strong> It cannot tell you on its own how the thyroid would perform without treatment. <a href="#s2">[2]</a></p>
<p>For adults with this form of hypothyroidism, clinicians generally recheck TSH <strong>6 to 8 weeks after a dose change</strong>, then every 6 to 12 months once stable. The body needs time to adjust. If the pituitary itself is the problem, clinicians rely more on free T4, the hormone circulating unattached to proteins. Pregnancy also requires a different schedule. <a href="#s3">[3, section 2]</a></p>
<h3>Two ways a supplement can change the picture</h3>
<p>Iron taken too close to the tablet can reduce the amount absorbed. Biotin, found in some hair and nail supplements, can interfere with certain laboratory tests and make the results misleading. Tell your care team about biotin before testing and ask when to pause it. These problems call for different responses, so review your routine before assuming the dose needs to change. <a href="#s3">[3]</a></p>
<h2 id="safety">Safety and warning signs</h2>
<p><strong>Call emergency services for chest pain, severe trouble breathing or fainting.</strong> Seek urgent medical advice for a new fast or irregular heartbeat. <a href="#s1">[1]</a> <a href="#s3">[3]</a></p>
<p>At the right dose, levothyroxine is generally well tolerated. Too much can cause shaking, sweating, trouble sleeping or a racing heart. Over time, excess hormone can increase the risk of abnormal heart rhythms and bone loss. Levothyroxine should never be used for weight loss. <a href="#s3">[3, boxed warning and section 5]</a></p>
<p>Persistent fatigue, feeling cold or constipation can occur with too little hormone, but other conditions can cause them too. Ask for a review of your symptoms, test results and medicines. If you miss a dose and are unsure what to do, check with your pharmacist before taking extra tablets. <a href="#s1">[1]</a> <a href="#s2">[2]</a></p>
<p><strong>Planning a pregnancy or newly pregnant?</strong> Contact your prescriber promptly. Continue prescribed treatment and follow your pregnancy plan. Hormone needs often increase early, and prenatal vitamins may contain iron or calcium. Tell your clinician about heart disease or adrenal problems as well, since these can affect how treatment starts. <a href="#s3">[3]</a> <a href="#s4">[4]</a></p>
<h2>Questions to bring to a visit</h2>
<ul><li>What caused my low thyroid levels, and how long might I need treatment?</li><li>Can we check my morning routine against my medicine and supplement list?</li><li>What was my last result, what is my target and when should I test again?</li></ul>
<h2 id="sources">Sources and scope</h2>
<p>This educational overview draws on selected US patient resources and prescribing information. It covers adult hormone replacement. It does not set individual doses or cover thyroid cancer treatment. A clinician or pharmacist can help apply it to your situation.</p>
<ol><li id="s1"><a href="https://medlineplus.gov/druginfo/meds/a682461.html">MedlinePlus · Levothyroxine</a> — use and side effects.</li>
<li id="s2"><a href="https://www.thyroid.org/hypothyroidism/">American Thyroid Association · Hypothyroidism</a> — causes, symptoms and testing.</li>
<li id="s3"><a href="https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=1e11ad30-1041-4520-10b0-8f9d30d30fcc">DailyMed · Synthroid tablet prescribing information</a> — timing, monitoring, interactions, warnings and pharmacology.</li>
<li id="s4"><a href="https://www.thyroid.org/hypothyroidism-in-pregnancy/">American Thyroid Association · Hypothyroidism in pregnancy</a>.</li></ol>
<p>Mohammad Kiyani · Project lead · <a href="about.html#contact">Report a correction</a> · <a href="https://github.com/k8yani/scienceinservice/blob/main/guides/levothyroxine/thyroid.py">View source on GitHub</a></p></div>"""
    head,tail=read('research').split('<main>')
    save('levothyroxine',head.replace('Research library |',title+' |')+'<main>'+body+'</main>'+tail.split('</main>')[1])
    for k in ['index','topics','research']:
        s=re.sub('<!--thyroid-->.*?<!--endthyroid-->','',read(k),flags=re.S)
        cls=' class="wrap"' if k=='index' else ''
        block=f'<!--thyroid--><section{cls}><h2>Medicine guides</h2><h3><a href="levothyroxine.html">{title}</a></h3><p>{desc}</p></section><!--endthyroid-->'
        assert '<!--pilots-->' in s
        save(k,s.replace('<!--pilots-->',block+'<!--pilots-->'))
    s=read('search')
    if '"levothyroxine.html"' not in s:
        item=['levothyroxine.html',title,desc,'Synthroid hypothyroidism TSH T4 T3 Mohammad Kiyani '+re.sub('<[^>]+>',' ',body)]
        save('search',s.replace('const records=[','const records=['+json.dumps(item)+','))
if __name__=='__main__':
    render()
