"""Vector PDF exports. All positions use a top-left origin."""
import textwrap
from urllib.parse import quote
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle

INK='#122f3c'
TEAL='#07675e'
RUST='#ac4928'
PAPER='#fbfaf5'

def sheet(w=8.5,h=11):
    global fig
    fig=plt.figure(figsize=(w,h),facecolor=PAPER)
    fig.add_artist(Rectangle((0,.983),1,.017,transform=fig.transFigure,color=TEAL))

def put(x,y,s,size=11,color=INK,bold=False,serif=False,url=None):
    return fig.text(x,1-y,s,va='top',color=color,fontsize=size,
                    fontfamily='DejaVu Serif' if serif else 'DejaVu Sans',
                    weight='bold' if bold else 'normal',url=url)

def wrap(x,y,text,width,size,step):
    for line in textwrap.wrap(text,width):
        put(x,y,line,size)
        y+=step
    return y

def save(pdf,number):
    put(.075,.95,'SCIENCE IN SERVICE     /     WORKING PAPER     •     14 DEC 2026     /     1.1.0',8,TEAL,True)
    put(.89,.95,f'{number:02}',9,TEAL,True)
    pdf.savefig(fig)
    plt.close(fig)

def publish(chapters,refs,rows,citation):
    from .metrics import metrics
    values = metrics(rows)
    with PdfPages('manuscript.pdf') as pdf:
        for j,lines in enumerate(chapters,1):
            sheet()
            put(.075,.052,'GLP-1 MEDICINES     /     RESEARCH BRIEF 001                                     SCIENCE IN SERVICE',9,TEAL,True)
            y=.1
            for line in textwrap.wrap(lines[0],40):
                put(.075,y,line,22,serif=True)
                y+=.042
            y+=.016
            for s in lines[1:]:
                if len(s)<70:
                    put(.075,y,s,12,TEAL,True)
                    y+=.026
                else:
                    y=wrap(.075,y,s,93,10.1,.0178)+.013
            print('Page',j,'body ends',round(y,2))
            if y>.94:
                raise ValueError('Page too long')
            if j==1:
                put(.075,.745,'ABOUT THIS REPORT    /    MOHAMMAD KIYANI',10,TEAL,True)
                wrap(.075,.78,'A targeted review of GLP-1 medicines and an exploratory reanalysis of SELECT. Pages 2-5 cover the evidence and methods. Page 6 discusses Islamic guidance. Counts and sources follow on pages 7-8.',87,10,.02)
            save(pdf,j)
        sheet()
        put(.075,.055,'APPENDIX A    /    SELECT    •    TABLES 2 AND 4',10,TEAL,True)
        put(.075,.103,'Observed risks and uncertainty',22,serif=True)
        for i,row in enumerate([None]+rows):
            y=.18+.044*i
            if i==0:
                vals=['Outcome','Drug','Placebo','Per 1,000 (95% CI)','Fisher p']
            else:
                p=row['fisher_p']
                vals=[('AE stop without GI reason' if row['id']=='remaining' else row['outcome']),str(row['drug']),str(row['placebo']),
                      "{:+.1f} ({:+.1f}, {:+.1f})".format(row['per1000'],row['lower'],row['upper']),
                      '—' if p=='' else ('<0.001' if p<.001 else f'{p:.4f}')]
            for x,val in zip([.075,.425,.511,.61,.837],vals):
                put(x,y,val,8.4,TEAL if not i else INK,not i)
        wrap(.075,.73,'Counts are people assigned to semaglutide ({mace[n_drug]:,}) or placebo ({mace[n_placebo]:,}). Differences are semaglutide minus placebo. AE = adverse event. GI = gastrointestinal. The last row is derived from adverse-event stops minus digestive stops. Dashes indicate no Fisher test. Intervals are pointwise and ignore censoring. See pages 2 and 5 for assumptions.'.format_map(values),90,10,.019)
        wrap(.075,.845,'Data release 1.0.0 includes select.csv, results.csv, Python analysis and tests. Secondary analysis of public group data only. No individual patient records were obtained.',90,10,.019)
        save(pdf,7)
        sheet()
        put(.075,.055,'SCIENCE IN SERVICE    /    RESEARCH BRIEF 001',10,TEAL,True)
        put(.075,.11,'References and project record',22,serif=True)
        put(.075,.17,'Select a title to open the source.',10)
        for i,(label,url) in enumerate(refs,1):
            put(.075,.185+i*.029,f'{i:02}    {label}',9.2,TEAL,url=quote(url,safe=':/#=,'))
        wrap(.075,.78,citation,91,10,.018)
        wrap(.075,.851,'Independent project. No institutional affiliation claimed. AI-assisted writing and analysis, without external review. Educational use only. This report offers neither personal medical advice nor a fatwa.',93,9.5,.018)
        save(pdf,8)
    poster(rows, values)

def poster(rows, values):
    sheet(24,16)
    put(.045,.05,'SCIENCE IN SERVICE     /     Mohammad Kiyani                SELECT safety analysis    •    Reanalysis                                        DEC 2026     /     v1.1.0',18,TEAL,True)
    put(.045,.10,'Semaglutide and the decision to stop treatment',54,serif=True)
    put(.046,.18,'Digestive events accounted for most of the difference in adverse-event discontinuation.',26)
    def block(x,y,title,paragraph,width=36):
        put(x,y,title,23,TEAL,True)
        return wrap(x,y+.04,paragraph,width,19,.023)
    block(.045,.27,'Population','SELECT assigned {total:,} adults aged 45 or older with cardiovascular disease, BMI of at least 27 and no diabetes to weekly semaglutide (target 2.4 mg) or placebo. Mean follow-up was 39.8 months.'.format_map(values))
    block(.045,.55,'Methods','Eight selected safety tests matched the published Fisher tests. We then split adverse-event stops by whether a digestive reason was recorded. We expected more than half the excess to involve digestive events.')
    put(.305,.27,'Difference per 1,000 assigned',23,TEAL,True)
    ax=fig.add_axes([.31,.325,.365,.305],facecolor='#eef3ef')
    ax.axvline(0,color='#889999',lw=1.6)
    for i,(idx,label) in enumerate([(0,'Major cardiovascular event'),(2,'Serious adverse event'),(3,'All adverse-event stops'),(4,'Stops with digestive event'),(-1,'Remaining stops')]):
        row=rows[idx]
        d=row['per1000']
        c=TEAL if d<0 else RUST
        y=4-i
        ax.plot([row['lower'],row['upper']],[y,y],lw=5,color=c)
        ax.plot(d,y,'o',ms=13,color=c)
        ax.text(-49,y+.28,label,fontsize=16,color=INK)
        ax.text(116,y+.21,f'{d:+.1f}',ha='right',fontsize=16,color=c,weight='bold')
    ax.set(xlim=(-52,120),ylim=(-.45,4.75),yticks=[],xticks=[-50,0,50,100])
    ax.tick_params(labelsize=15)
    ax.spines[:].set_visible(False)
    wrap(.31,.728,'Semaglutide minus placebo. Bars show 95% Newcombe intervals. Proportions ignore censoring. Outcomes can overlap.',57,17,.022)
    block(.71,.27,'Interpretation','Digestive events accounted for {gi[per1000]:.1f} of the {stop[per1000]:.1f} extra stops per 1,000 ({share:.1f}% of the gap). The remainder was {remaining[per1000]:+.1f} per 1,000 (95% CI −{below:.1f} to {remaining[upper]:+.1f}).'.format_map(values),34)
    block(.71,.52,'Limits','This post hoc partition cannot establish causes. Stopping a drug and having a cardiovascular event differ in severity. These estimates cannot be combined into a single benefit score.',34)
    put(.045,.852,'SOURCES    Lincoff et al. NEJM 2023, Tables 2 and 4 • doi:10.1056/NEJMoa2307563     /     Newcombe, Stat Med 1998 • PMID 9595617',17,TEAL,True)
    put(.045,.899,'Independent working paper • AI-assisted • No external review • See manuscript for complete results and sources.',17)
    fig.savefig('poster.pdf')
    plt.close(fig)
