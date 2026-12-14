"""Python 3.9+. Reproduce pilot estimates from published aggregates only."""
from math import exp, log, sqrt
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# PMID, sitagliptin n and percent, sulfonylurea n and percent, published RR
TRIALS = [('21951832',507,6.7,514,13.2,.51),('22738801',421,3.8,427,7.3,.52)]
# PMC8006839 Table 3: cases and person-years, SA then US white, published adjusted IRR
COHORT = [('Men','<25',66,3523,65,10384,2.99),
          ('Men','25–29.9',62,1710,276,18712,2.46),
          ('Men','≥30',24,558,242,6810,1.21),
          ('Women','<25',49,2214,89,21171,5.27),
          ('Women','25–29.9',67,1891,155,12999,2.97),
          ('Women','≥30',69,1303,209,8190,2.07)]

def recover(n,p):
    """Only accept a unique integer compatible with rounding to one decimal."""
    values = [i for i in range(n+1) if abs(100*i/n-p)<.05]
    if len(values)!=1:
        raise ValueError("Ambiguous or incompatible percentage")
    return values[0]

def ratio(a,n,b,m,person_time=False):
    """Log risk ratio or log incidence rate ratio with sampling variance."""
    if min(a,b,n,m)<=0 or (not person_time and (a>=n or b>=m)):
        raise ValueError("Requires positive, non-boundary data")
    return log(a*m/(b*n)), 1/a+1/b-(0 if person_time else 1/n+1/m)

def interval(y,v):
    return tuple(exp(y+z*sqrt(v)) for z in (0,-1.96,1.96))

def pool(rows):
    """Common effect, inverse variance on log scale. Also return Cochran Q."""
    w=sum(1/v for y,v in rows)
    u=sum(y/v for y,v in rows)/w
    return interval(u,1/w),sum((y-u)**2/v for y,v in rows)

def estimates():
    studies=[]
    for pmid,n,p,m,q,ref in TRIALS:
        a,b=recover(n,p),recover(m,q)
        studies.append(ratio(a,n,b,m))
        yield [pmid,'risk',a,n,b,m,*interval(*studies[-1]),ref]
    yield ['Combined','risk','','','','',*pool(studies)[0],'']
    for sex,bmi,a,n,b,m,ref in COHORT:
        yield [sex+' BMI '+bmi,'rate',a,n,b,m,*interval(*ratio(a,n,b,m,True)),ref]

def validate():
    rows=list(estimates())
    assert [r[2:6] for r in rows[:2]]==[[34,507,68,514],[16,421,31,427]]
    assert [round(r[6],2) for r in rows[:2]]==[.51,.52]
    assert [[round(x,2) for x in r[7:9]] for r in rows[:2]]==[[.34,.75],[.29,.94]]
    assert abs(rows[2][6]-50*941/(928*99))<.002
    assert all(abs(r[6]-r[-1])<.04 for r in rows[3:])
    assert [round(r[2]*1000/r[3],1) for r in rows[3::3]]==[18.7,22.1]
    assert interval(*ratio(10,100,10,100))[0]==1
    assert abs(pool([(0,1),(log(4),1)])[0][0]-2)<1e-10
    for fn,args in [(recover,(3000,5)),(ratio,(0,1,2,10))]:
        try:
            fn(*args)
        except ValueError:
            continue
        raise AssertionError(args)

if __name__=='__main__':
    validate()
    with (ROOT/'community.csv').open('w',newline='',encoding='utf8') as out:
        writer=csv.writer(out,lineterminator='\n')
        writer.writerow('study_or_stratum,measure,events_A,people_or_PY_A,events_B,people_or_PY_B,crude_ratio,lower95,upper95,published_ratio'.split(','))
        writer.writerows(estimates())
