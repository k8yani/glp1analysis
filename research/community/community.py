"""Run after library_site.render or run directly on the existing static site."""
from pathlib import Path
import json, html, re
from research.community.community_analysis import estimates, validate, narrative
V = narrative()

repo='https://github.com/k8yani/scienceinservice'
email='admin@scienceinservice.com'
titles=['Ramadan fasting and type 2 diabetes','Cardiometabolic health in South Asian populations']
slugs=['ramadan','south-asian']
sub=['Glycemic outcomes and diabetes management during Ramadan','Limitations of conventional cardiometabolic screening measures']
desc=['Compare low blood sugar reports across treatments and prepare for a Ramadan consultation.','Explore what BMI and waist measurements tell us about diabetes and heart health.']
sources=[
[('Al Sifri et al. (2011) · Diary analysis, {first[count]:,} participants','https://pubmed.ncbi.nlm.nih.gov/21951832/'),
('Aravind et al. (2012) · India and Malaysia, {second[count]} participants','https://pubmed.ncbi.nlm.nih.gov/22738801/'),
('STEADFAST (2014) · HbA1c and hypoglycemia','https://pmc.ncbi.nlm.nih.gov/articles/PMC4045264/'),
('Continuous glucose monitoring (2019) · Early and late Ramadan','https://pubmed.ncbi.nlm.nih.gov/30348064/'),
('Diabetes UK · Planning for Ramadan','https://www.diabetes.org.uk/about-diabetes/looking-after-diabetes/ramadan'),
('Diabetes UK · Responding to low glucose','https://www.diabetes.org.uk/living-with-diabetes/eating/fasting')],
[('CARRS and ARIC (2021) · Table 3, age-adjusted incidence','https://pmc.ncbi.nlm.nih.gov/articles/PMC8006839/'),
('Araneta et al. (2015) · Sensitivity by Asian American subgroup','https://pmc.ncbi.nlm.nih.gov/articles/PMC4407753/'),
('CARRS (2017) · Six measures of body size and fat distribution','https://pmc.ncbi.nlm.nih.gov/articles/PMC5407781/'),
('American Heart Association · US South Asian heart health research','https://newsroom.heart.org/news/heart-disease-risk-factors-appeared-at-younger-age-among-south-asian-adults-in-the-u-s')]]
summaries=['In two randomized trials, fewer participants reported symptoms of low blood sugar after switching to sitagliptin than after continuing a sulfonylurea. Both trials compared medicines among people planning to fast. Neither established whether fasting was safe for a particular person.',
'In a US South Asian sample, a BMI threshold of 25 would have missed about {missed[25]:.0f} in 100 participants with newly detected diabetes. Waist measurements offer additional context, but the studies do not establish a single best screening rule.']
methods=[
"""<h2>Replication and research question</h2>
<p>Al Sifri and colleagues [1] reported a relative risk of {first[row][9]:.2f} (95% CI 0.34–0.75) among {first[count]:,} of {first[randomized]:,} randomized participants. The only integer counts consistent with the rounded percentages were {first[row][2]}/{first[row][3]} and {first[row][4]}/{first[row][5]}. A crude calculation gives {first[row][6]:.3f}. It agrees at reported precision with the published Mantel–Haenszel estimate without reproducing country stratification.</p>
<p>Does this contrast persist in a second setting, and do other glucose outcomes move together? We hypothesized fewer participants with at least one symptomatic episode on sitagliptin during Ramadan. We treated HbA1c and glucose variability as separate secondary outcomes.</p>
<h2>Two trials with a common endpoint</h2>
<p>Aravind et al. [2] analyzed {second[count]} of {second[randomized]} randomized participants. The reconstructed counts were {second[row][2]}/{second[row][3]} versus {second[row][4]}/{second[row][5]}, yielding {second[row][6]:.3f} against a reported {second[row][9]:.2f}. Both comparisons involve switching from a sulfonylurea to sitagliptin versus continuing a sulfonylurea, with or without background metformin. We counted each diary respondent once, regardless of repeated symptoms.</p>
<p>We combined log risk ratios using inverse sampling variance under a common-effect assumption. For events a and b in groups n and m, variance was 1/a − 1/n + 1/b − 1/m. We exponentiated the estimate ±1.96 standard errors. The pooled estimate was {pool[6]:.3f} (95% CI {pool[7]:.3f}–{pool[8]:.3f}). Excluding either trial left estimates of {first[row][6]:.2f} or {second[row][6]:.2f}. The absolute gaps differed, at {first[gap]:.1f} and {second[gap]:.1f} percentage points using reported percentages.</p>
<p>Diary nonresponse excluded {first[excluded]} and {second[excluded]} participants. Open treatment assignment could change symptom reporting. Symptoms do not require biochemical confirmation. Differences in sulfonylurea selection and underlying risk limit transportability. Two selected trials cannot reliably characterize heterogeneity or publication bias.</p>
<h2>Average glucose and daily swings</h2>
<p>STEADFAST [3] compared vildagliptin with gliclazide alongside frequent contact and Ramadan advice. Adjusted HbA1c changes were +0.05 and −0.03 percentage points (p = 0.165). Any hypoglycemia occurred in 6.0% versus 8.7% (p = 0.173). Neither comparison establishes equivalence. Different drugs and event definitions precluded inclusion in our pooled contrast.</p>
<p>In 33 adults treated without insulin [4], mean amplitude of glycemic excursions rose early in Ramadan (p = 0.006). The later comparison and changes in coefficient of variation and time below range were nonsignificant. Short sensor windows can miss events. HbA1c integrates glucose over weeks, so it can obscure brief swings around meals.</p>
<h2>Systematic review protocol · draft</h2>
<p>Eligible studies will enroll adults with type 2 diabetes observing Ramadan or intending to fast. Include randomized drug or education comparisons and controlled or within-person cohorts with baseline measures. Exclude inseparable mixed diabetes types, pregnancy-only samples, case reports and studies without a glycemic endpoint. Record actual fasting days and interruptions separately from assigned treatment.</p>
<p>Extract medication, dose changes, insulin use, education, prior hypoglycemia, monitoring schedule and missing diaries. Separate symptomatic, meter-confirmed and assistance-requiring events. Compare baseline with early and late Ramadan sensor windows and the first post-Ramadan HbA1c, recording exact dates. Keep paired changes separate from parallel contrasts. Require change-score variance for paired pooling.</p>
<p>Assess randomized outcomes with RoB 2 and nonrandomized interventions with ROBINS-I. Group by drug pair, endpoint definition and follow-up. Retain narrative results when incompatible. Compare common and random effects when estimable and grade certainty per outcome. Would the drug contrast persist with blinded sensor ascertainment and comparable education?</p>""",
"""<h2>Replication and research question</h2>
<p>Table 3 of the CARRS–ARIC comparison [1] reports diabetes incidence among adults aged 45 or older. The South Asian participants lived in Chennai, Delhi and Karachi. We reconstructed the contrast with US White participants across six sex and BMI strata. The original paper also includes US Black participants, outside this pilot contrast.</p>
<p>For men below BMI 25, {Men[row][2]} cases over {Men[row][3]:,} person-years versus {Men[row][4]} over {Men[row][5]:,} yield {Men[a]:.1f} versus {Men[b]:.1f} per 1,000 person-years. The crude ratio of {Men[row][6]:.2f} compares with a published adjusted ratio of {Men[row][9]:.2f}. For women, {Women[row][2]}/{Women[row][3]:,} versus {Women[row][4]}/{Women[row][5]:,} yield {Women[a]:.1f} versus {Women[b]:.1f}. The study reports 22.2 versus 4.2 after adjustment. Aggregate totals cannot recover individual ages.</p>
<p>How much existing disease might a BMI gate overlook, and does a waist measure consistently discriminate better? We expected a threshold of 23 to capture more cases than 25 and explored whether waist-based measures ranked consistently across outcomes.</p>
<h2>Three different questions about risk</h2>
<p><strong>Incidence [1].</strong> We divided new cases by person-time and calculated independent Poisson log-rate intervals using variance 1/a + 1/b for case counts a and b. All six crude ratios were within 0.04 of the published adjusted estimates. For men at BMI ≥30, the crude interval includes 1. Ratios narrowed at higher BMI while absolute rates in South Asian participants increased. A smaller ratio can coexist with a greater burden of disease.</p>
<p><strong>Detection [2].</strong> Among South Asian participants in a US study of Asian American adults aged 45 or older without known diabetes, sensitivity was {sens[23]:.1f}% at BMI ≥23 and {sens[25]:.1f}% at ≥25. The difference is {delta:.1f} percentage points among people with diabetes. Lowering the gate expands testing. Sensitivity alone cannot quantify additional tests among people without diabetes or the benefit of earlier diagnosis.</p>
<p><strong>Discrimination [3].</strong> A cross-sectional CARRS analysis of 8,892 adults aged 20–60 in 2010–11 compared six indices including BMI, waist circumference and waist-to-height ratio. Waist-to-height models had areas under the ROC curve of 0.77 and 0.80 for diabetes in men and women, and 0.70 and 0.78 for hypertension. AUC measures how well a model ranks cases above noncases. It does not show whether predicted probabilities are accurate. No index consistently outperformed the others statistically.</p>
<h2>Limits of the comparison</h2>
<p>Geography, calendar period, follow-up, socioeconomic conditions and diagnostic methods can differ across cohorts. These comparisons cannot isolate ancestry as a cause. The CARRS reports may share participants. Neither cross-sectional detection nor diabetes incidence measures future heart attacks. Urban data from three cities cannot represent every South Asian community.</p>
<h2>Scoping review protocol · draft</h2>
<p>Include adult population studies reporting a distinct South Asian sample in South Asia or the diaspora, measured anthropometry and a defined diabetes, hypertension, lipid or cardiovascular outcome. Exclude pediatric and pregnancy-only series, unstratified Asian aggregates and studies without a reference outcome. Map country, migration setting, age, sex, recruitment, waist measurement site, threshold origin, missingness, diagnostic standard and follow-up.</p>
<p>Separate prevalence, diagnostic accuracy, incident disease and cardiovascular events. Chart sensitivity alongside specificity, calibration and external validation where available. Flag verification bias, thresholds optimized in the evaluation sample and reuse of cohorts. Compare measures within the same sample before comparing across settings. No pooled accuracy estimate is planned. Does adding waist circumference to age, family history and BMI improve calibration in an independent diaspora cohort?</p>"""]

guides=[
"""<h2>Preparing for Ramadan with type 2 diabetes</h2>
<p>Bring this sheet to a visit before Ramadan. Tell your diabetes team what time you expect to eat suhoor and iftar, how long you expect to fast and whether you had low blood sugar last year. Ask whether fasting would be unsafe for you. Do not change a dose or switch medicines on your own.</p>
<h3>Write down your plan together</h3>
<ol><li>Which medicines should I take, how much and when? Bring your medicine list.</li><li>When should I check my blood sugar during the day and after iftar? Checking blood sugar does not break the fast according to Diabetes UK [5].</li><li>What readings mean I should break the fast? Who can help if I become unwell during prayers or at work?</li></ol>
<p><strong>If your blood sugar is too low or too high, break the fast.</strong> If you feel shaky, sweaty or confused, break the fast immediately and follow your low blood sugar treatment plan [5, 6]. Ask your team in advance how to respond to high readings or illness.</p>
<h3>For a mosque discussion</h3><p>Two people take different medicines and eat the same meals. Can they use the same plan? Ask a diabetes educator to explain why the answer depends on each person’s health, medicines and prior lows. Offer a private place to check glucose and space for people who need to eat. Keep personal health details private.</p>""",
"""<h2>Looking beyond the scale</h2>
<p>BMI compares weight with height. A waist measurement describes where some of that weight is carried. Neither tells you your blood sugar, blood pressure or cholesterol. A person can have diabetes even if their weight has barely changed.</p>
<h3>What “missed” means</h3><p>Imagine 100 people who already have diabetes like those in the US South Asian subgroup [2]. If only people with a BMI of 25 or more were offered testing, about {missed[25]:.0f} would be left out. At 23, about {missed[23]:.0f} would be left out. These numbers describe people who already have diabetes. They do not describe your chance of developing it.</p>
<h3>Bring three questions to a visit</h3><ol><li>My relatives developed diabetes or heart disease at these ages. Does that change when I should be tested?</li><li>When were my blood pressure, cholesterol and blood sugar last checked? What did the results mean?</li><li>Would a waist measurement add useful information for me? How would it change the next step?</li></ol>
<h3>For a family or community discussion</h3><p>Invite participants to name a meal their household shares, whether that includes roti, rice, dal or something else. Ask what advice would fit the person who buys groceries and the person who cooks. Avoid assuming that every family eats alike. Close by asking each person to explain why a scale alone cannot answer a question about blood sugar.</p>"""]
queries=['(Ramadan OR Ramadhan) AND ("type 2 diabetes" OR T2DM OR NIDDM)','("South Asian" OR India OR Pakistan OR Bangladesh OR Nepal OR "Sri Lanka" OR Bhutan OR Maldives OR Afghanistan) AND (BMI OR "body mass index" OR waist OR anthropometry) AND (diabetes OR hypertension OR cardiovascular OR dyslipidemia)']
style="""<style>
body{margin:3% auto;max-width:850px;padding:0 5%;font:18px/1.55 Arial;color:#173b55;overflow-wrap:anywhere}h1,h2,h3{font-family:Georgia;line-height:1.15}a{color:#075d91}small{color:#00675f}
</style>"""
css="""<style>
.sheet{border-left:5px solid #008477;background:#eff8f7;padding:16px 22px;margin:20px 0}.sheet h2:first-child{margin-top:0}
details{padding:14px 0;border-bottom:1px solid #abc}summary{cursor:pointer;font-weight:bold;color:#075d91}
meter{display:block;width:100%;height:22px;accent-color:#00756b}
@media print{.utility,.mast,.bar,.bottom,.skip,.actions{display:none!important}details,li{break-inside:avoid}body{font-size:11pt}}
</style>"""
methods = [v.format_map(V) for v in methods]
guides = [v.format_map(V) for v in guides]
summaries = [v.format_map(V) for v in summaries]
sources = [[(label.format_map(V),url) for label,url in group] for group in sources]

def plot(i,poster=False):
    rows=list(estimates())[3:] if i else list(estimates())[:2]
    unit=' per 1,000 person-years' if i else '%'
    labels=['South Asian','US White'] if i else ['Sitagliptin','Sulfonylurea']
    out='<p>Crude rates per 1,000 person-years · Select a sex and BMI group (kg/m²).</p>' if i else '<p>Percentage reporting symptoms during Ramadan · Select a trial.</p>'
    if poster: out=''
    for j,(name,_,a,n,b,m,rr,lo,hi,ref) in enumerate(rows):
        if poster and i and j%3: continue
        label=html.escape(name) if i else ['Al Sifri [1]','Aravind [2]'][j]
        out+=f'<h3>{label}</h3>' if poster else '<details'+(' open' if j==0 else '')+f'><summary>{label}</summary>'
        for key,x,y in zip(labels,[a,b],[n,m]):
            rate=x/y*(1000 if i else 100)
            out+=f'<div>{key} · {x}/{y:,} · <strong>{rate:.1f}{unit}</strong><meter aria-label="{key}" max="{60 if i else 15}" value="{rate}"></meter></div>'
        out+=f'Crude ratio {rr:.2f} (95% CI {lo:.2f}–{hi:.2f}) · Published {ref:.2f}'
        if not poster: out+='</details>'
    return out

def explore(i):
    if i:
        title='People missed per 100 with diabetes [2]'
        choices=[('BMI ≥23',round(V['missed'][23],1)),('BMI ≥25',round(V['missed'][25],1))]
        caption='US South Asian subgroup · 100 minus sensitivity. Only the two published cutoffs are shown.'
    else:
        title='Fewer people reporting symptoms per 1,000'
        choices=[('Al Sifri [1]',round(10*V['first']['gap'])),('Aravind [2]',round(10*V['second']['gap']))]
        caption='Difference between published percentages, scaled to 1,000 diary respondents. This is a group comparison.'
    options=''.join(f'<option value="{v}">{k}</option>' for k,v in choices)
    start=choices[0][1]
    return f"""<div class="sheet"><label for="contrast">{title}</label>
    <select id="contrast" style="font:inherit;padding:6px">{options}</select>
    <meter id="comparison" aria-label="{title}" value="{start}" max="100"></meter>
    <output id="estimate" for="contrast">{start}</output> · {caption}</div>
    <script>document.getElementById('contrast').onchange=function(){{
    document.getElementById('comparison').value=this.value
    document.getElementById('estimate').value=this.value
    }}</script>"""

def render():
    validate()
    def read(key): return Path(key+'.html').read_text()
    def save(key,data): Path(key+'.html').write_text(data.strip(),encoding='utf8')
    base=read('about')
    head=base.split('<main>')[0].replace(css,'')
    foot='</main>'+base.split('</main>')[1].replace('mohammad@kiyani.net',email)
    about=f"""<h1>About Science in Service</h1><p>Science in Service aims to make clinical research practical in everyday medical visits while keeping every estimate traceable to its primary source and Python code.</p>
<h2>Why I started Science in Service</h2><p>This project grew out of two experiences that showed me how wide the gap can be between published medical evidence and the questions families actually carry into appointments. At home, my mother began asking me practical questions about her thyroid medication—why breakfast timing mattered, why certain supplements had to be spaced apart, and why she still needed the tablet when her blood test came back normal. Looking up the prescribing information and thyroid society guidance together led to the <a href="levothyroxine.html">levothyroxine guide</a>.</p>
<p>My experience at a community health fair reinforced the same lesson on a larger scale. Seeing how many people had straightforward, urgent questions about diabetes screening, fasting during Ramadan, and newer weight or heart medicines made it clear that technical papers alone are not enough—communities need clear, culturally aware summaries they can bring straight to a clinician.</p>
<h2>Three research pillars</h2>
<div class="sheet"><h3>Clinical Evidence</h3><p>Compare benefits, harms and uncertainty in the same population. The <a href="glp1.html">GLP-1 review</a> examines why people stopped treatment alongside cardiovascular outcomes.</p></div>
<div class="sheet"><h3>Community Health</h3><p>Start with decisions people face in their own setting. Our pilots explore <a href="ramadan.html">fasting during Ramadan</a> and <a href="south-asian.html">diabetes screening in South Asian communities</a>.</p></div>
<div class="sheet"><h3>Knowledge Accessibility</h3><p>Translate estimates into everyday language. The <a href="south-asian-guide.html">screening guide</a> explains who a threshold might miss. The <a href="ramadan-guide.html">Ramadan worksheet</a> helps readers prepare for a clinical visit.</p></div>
<h2>What each project owes its readers</h2><p>Each project pairs a research report with a public resource. Our standard is to reproduce a published result first, document the data and code, report inconclusive findings and explain what remains uncertain. A pilot uses selected studies. A completed review requires documented searching, screening and appraisal.</p>
<h2 id="contact">Mohammad Kiyani</h2><p>Author and project lead · Independent student-led educational work · <a href="https://www.linkedin.com/in/mohammadkiyani/">LinkedIn</a> · <a href="{repo}">GitHub</a></p>
<p><strong>Authorship and verification:</strong> Mohammad Kiyani designed the project scope, transcribed published aggregate counts from primary trials and cohort tables, ran the statistical replications and wrote the Python verification tests. AI tools assisted with literature query drafting, initial prose editing and static-site/build implementation, with automated consistency checks. Independent source verification remains pending.</p>
<p><strong>Review status:</strong> The pilots, working paper and medication guides currently await independent clinical and epidemiological review. No institutional endorsement is claimed. The guides are discussion drafts for review before community distribution; personal treatment decisions belong with a qualified clinician.</p>
<p>For corrections, clinical or faculty review, or community partnerships, write to <a href="mailto:{email}">{email}</a>. Include the page, disputed passage and source. Please omit private medical information.</p>"""
    save('about',head+css+'<main><div class="wrap inner">'+about+'</div>'+foot)
    entries=''
    records=[]
    for i,s in enumerate(slugs):
        title=titles[i]
        kind=['Systematic review protocol and exploratory meta-analysis','Scoping review protocol and cohort reanalysis'][i]
        entries+=f'<div class="entry"><h3><a href="{s}.html">{title}</a></h3><p>{desc[i]}</p><a href="{s}-guide.html">Community guide · draft</a></div>'
        records.append([s+'.html',title,desc[i],kind+' Mohammad Kiyani '+['Ramadan fasting Islam diabetes glucose HbA1c hypoglycemia CGM sitagliptin','South Asian BMI waist heart diabetes screening CARRS Pakistan India'][i]])
        records.append([s+'-guide.html',title+' · community guide',desc[i],'community guide worksheet clinic visit Mohammad Kiyani '+['Ramadan fasting suhoor iftar blood sugar mosque','South Asian BMI waist screening family discussion'][i]])
        refs='<ol>'+''.join(f'<li><a href="{u}">{t}</a></li>' for t,u in sources[i])+'</ol>'
        meta=f'<p>Science in Service · {kind} · Pilot v0.1.0 · 14 December 2026<br>Project lead · Mohammad Kiyani · Independent · AI-assisted · No external review</p>'
        cite=f'<p>Suggested citation · Science in Service. {title}. Independent pilot report v0.1.0. 2026 Dec 14. <a href="{repo}/blob/main/docs/{s}.html">Source record</a>.</p>'
        report=f"""<h1>{title}</h1>{meta}<h2>{sub[i]}</h2><p>{summaries[i]}</p>
<p>Targeted literature search, 14 December 2026. We selected published aggregates from PubMed and PubMed Central using topic searches for {['Ramadan sitagliptin sulfonylurea, STEADFAST HbA1c and Ramadan glucose variability','CARRS BMI incidence, waist discrimination and Asian American BMI sensitivity'][i]}. Publication versions are listed below. No participant files were accessed. Selection was purposive and extraction was not independently duplicated. The protocol below follows the pilot and is unregistered.</p>
<h2>Explore the data</h2>{explore(i)}{plot(i)}{methods[i]}
<h3>Planned search and verification</h3><p>Starting PubMed query, to be expanded with controlled vocabulary and spelling variants before screening</p><div class="sheet">{queries[i]}</div>
<p>Search PubMed, Embase and {['CENTRAL','Scopus'][i]} from inception without language restrictions. Archive each search, date and yield. Check citations and deduplicate by DOI, PMID and title. Two reviewers should independently screen titles, abstracts and full texts, reconcile decisions with a third reviewer, log exclusions and cross-check extracted data. Link overlapping samples by center and recruitment period. Report flow and amendments under {['PRISMA 2020','PRISMA-ScR'][i]}. These steps remain pending.</p>
<h2>Data and reproducibility</h2><p><a href="{repo}">Public repository</a> · <a download href="community_analysis.py">Python analysis and tests</a> · <a download href="community.csv">Results (CSV)</a> · <a href="trials.csv">Trial inputs</a> · <a href="cohort.csv">Cohort inputs</a> · <a href="screening.csv">Screening inputs</a></p>
<p>Save the script and three input CSVs together. Run <code>python3 community_analysis.py</code> with Python 3.9 or newer. Risk rows compare sitagliptin with sulfonylurea using reconstructed counts. Rate rows compare South Asian with US White cohorts using person-years. All intervals are approximate. Checks cover reported ratios, invalid inputs and a known pooling result.</p><h2>Sources</h2>{refs}{cite}"""
        note='<p><strong>Discussion draft · Clinical review pending.</strong> Use with a healthcare professional. This sheet cannot determine individual treatment or screening.</p>'
        guide=f'<h1>{title}</h1>'+note+guides[i]+f'<p>{summaries[i]}</p>'+refs+meta+f'<a href="{s}.html">Read the analysis</a>'
        result=['Combined risk ratio {pool[6]:.2f} (95% CI {pool[7]:.2f}–{pool[8]:.2f})','Diabetes incidence below BMI 25'][i].format_map(V)
        poster=f"""<style>body{{max-width:1150px}}.panel{{display:grid;grid-template-columns:1fr 1fr;gap:4%}}@media screen and (max-width:650px){{.panel{{display:block}}}}@media print{{@page{{size:A3 landscape;margin:15mm}}body{{font-size:14pt;max-width:none;margin:0;padding:0}}}}</style>
<h1>{title}</h1>{meta}<div class="panel"><div><h2>{sub[i]}</h2><p>{summaries[i]}</p>
<h2>Design and interpretation</h2><p>{['Two randomized diary comparisons, {total:,} respondents. We reconstructed counts from rounded percentages and pooled log risk ratios by inverse variance. The absolute gaps were {first[gap]:.1f} and {second[gap]:.1f} percentage points.','We reconstructed crude incidence ratios from Table 3 [1] using Poisson intervals. A separate US study [2] found sensitivity of {sens[23]:.1f}% at BMI 23 versus {sens[25]:.1f}% at 25.'][i].format_map(V)}</p>
<p>{['Self-report and missing diaries limit interpretation. A different drug comparison [3] showed no significant HbA1c difference.','Age adjustment cannot be recovered from these totals. Geography differs between cohorts. No body measure consistently ranked first [3].'][i]}</p></div><div class="sheet"><h2>{result}</h2>{plot(i,True)}</div></div><h3>Selected studies · Pilot sample</h3>{refs}<a href="{repo}">{repo}</a>"""
        links=''
        for ext,body in [('manuscript',report),('poster',poster),('guide',guide)]:
            file=s+'-'+ext
            body=re.sub(r'href="(?!https:)([^"]+)"',r'href="https://scienceinservice.com/\1"',body)
            save(file,'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+' · '+ext+'</title>'+style+css+'</head><body><main><div class="actions"><a href="https://scienceinservice.com/'+s+'.html">Project</a> · <button onclick="window.print()">Print or save PDF</button></div>'+body+'</main></body></html>')
            links+=f'<p><a href="{file}.html">{ext.capitalize()}</a> · <a href="{file}.html" download>Download HTML</a></p>'
        save(s,head.replace('About |',title+' |').replace(' aria-current="page"','')+css+'<main><div class="wrap inner"><a href="research.html">Research library</a><div class="sheet">Pilot analysis · Review incomplete · Clinical review pending'+links+'</div>'+report+'</div>'+foot)

    def block(wrap=False):
        cls=' class="wrap"' if wrap else ''
        return f'<!--pilots--><section{cls}><h2>Community health pilots</h2>'+entries+'</section><!--endpilots-->'
    for k in ['index','research','topics','methods','search']:
        page=re.sub('<!--pilots-->.*?<!--endpilots-->','',read(k),flags=re.S).replace('mohammad@kiyani.net',email)
        if k=='search':
            if '"ramadan.html"' not in page:
                page=page.replace('const records=[','const records=['+json.dumps(records)[1:-1]+',')
        elif k=='index':
            page=page.replace('<div class="pale">',block(wrap=True)+'<div class="pale">').replace('Popular searches','Suggested searches')
        elif k=='research':
            page=page.replace('<h2>Downloads</h2>','<h2>GLP-1 downloads</h2>').replace('</div></main>',block()+'</div></main>')
        else:
            page=page.replace('Choose a topic to open the relevant section of the GLP-1 review.','Explore clinical evidence and community health projects.').replace('</div></main>',block()+'</div></main>')
        save(k,page)

if __name__=='__main__':
    render()
