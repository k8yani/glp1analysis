"""Python 3.9+. Reproduce pilot estimates from published aggregates only."""
from math import exp, log, sqrt
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def inputs(name):
    with (ROOT / (name+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))

trial_inputs = inputs('trials')
TRIALS = [(r['pmid'], int(r['n_A']), float(r['pct_A']), int(r['n_B']),
           float(r['pct_B']), float(r['published_rr'])) for r in trial_inputs]
COHORT = [(r['sex'], r['bmi'], int(r['cases_A']), int(r['person_years_A']),
           int(r['cases_B']), int(r['person_years_B']), float(r['adjusted_irr']))
          for r in inputs('cohort')]
sensitivity = {int(r['bmi']): float(r['sensitivity_pct']) for r in inputs('screening')}

def narrative():
    rows = list(estimates())
    result = dict(pool=rows[2], total=sum(r[3]+r[5] for r in rows[:2]),
                  delta=sensitivity[23]-sensitivity[25], sens=sensitivity,
                  missed={k:100-v for k,v in sensitivity.items()})
    for i, key in enumerate(('first','second')):
        r = rows[i]
        result[key] = dict(row=r, count=r[3]+r[5], randomized=int(trial_inputs[i]['randomized']),
                           excluded=int(trial_inputs[i]['randomized'])-r[3]-r[5], gap=TRIALS[i][4]-TRIALS[i][2])
    for r in rows[3:]:
        sex, bmi = r[0].split(' BMI ')
        if bmi == '<25':
            result[sex] = dict(row=r, a=1000*r[2]/r[3], b=1000*r[4]/r[5])
    return result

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
    if [r[0] for r in rows[:2]] != ['21951832','22738801'] or len(rows)!=9:
        raise ValueError('Recheck study and citation mapping')
    if any(round(r[6],2)!=r[-1] or r[6]>=1 for r in rows[:2]):
        raise ValueError('Recheck trial results and interpretation')
    if not 0 <= sensitivity[25] < sensitivity[23] <= 100:
        raise ValueError('Recheck screening data')
    for sex in ('Men','Women'):
        strata = [r for r in rows if r[0].startswith(sex)]
        if [r[0].split(' BMI ')[1] for r in strata] != ['<25','25–29.9','≥30'] or any(
            a[6]<=b[6] or a[2]/a[3]>=b[2]/b[3] for a,b in zip(strata,strata[1:])):
            raise ValueError('Reassess BMI trend')
    if not (rows[5][7]<=1<=rows[5][8] and all(abs(r[6]-r[-1])<.04 for r in rows[3:])):
        raise ValueError('Recheck cohort interpretation')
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
