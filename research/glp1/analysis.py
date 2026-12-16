"""SELECT reanalysis. Python 3.9+, standard library only. Counts are people."""
import csv
import math
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent
with (ROOT/'select.csv').open(encoding='utf8') as inputs:
    (N, M), = {(int(r['n_drug']), int(r['n_placebo'])) for r in csv.DictReader(inputs)}
Z = NormalDist().inv_cdf(.975)


def fisher(a, b, n=N, m=M):
    """Two-sided Fisher test. Condition on margins, sum tables no likelier than observed."""
    k = a + b
    def log_choose(x, y):
        return math.lgamma(x+1)-math.lgamma(y+1)-math.lgamma(x-y+1)
    logs = [log_choose(n, i)+log_choose(m, k-i)
            for i in range(max(0, k-m), min(n, k)+1)]
    threshold = logs[a-max(0, k-m)] + 1e-9
    peak = max(logs)
    return (math.fsum(math.exp(x-peak) for x in logs if x <= threshold)
            / math.fsum(math.exp(x-peak) for x in logs))


def wilson(a, n):
    """Wilson score interval without continuity correction."""
    p, t = a/n, Z**2/n
    h = Z*math.sqrt((p*(1-p)+t/4)/n)
    return ((p+t/2-h)/(1+t), (p+t/2+h)/(1+t))


def difference(a, b, n=N, m=M):
    """Newcombe independent proportions method 10, drug minus placebo."""
    x, y = a/n, b/m
    l, u = wilson(a, n)
    v, w = wilson(b, m)
    return x-y, x-y-math.hypot(x-l, w-y), x-y+math.hypot(u-x, y-v)


def calculate():
    with (ROOT/'select.csv').open(encoding='utf8') as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        if not (0 <= int(row['drug']) <= N and 0 <= int(row['placebo']) <= M):
            raise ValueError('Count outside denominator')
        for key in ('source_doi','notes'):
            row.pop(key)
    by_id = {r['id']:r for r in rows}
    # Replicate the reported safety tests first. No Fisher test for time-to-event rows.
    for r in rows:
        a, b = int(r['drug']), int(r['placebo'])
        r.update(n_drug=N, n_placebo=M, fisher_p='')
        if r['table']=='4':
            p = fisher(a,b)
            target = r['p_published']
            if not (p < .001 if target=='<0.001' else f'{p:.2f}'==target):
                raise ValueError('Published test mismatch: '+r['id'])
            r['fisher_p'] = p
    # Exploratory partition. A person with multiple reasons including GI stays in GI.
    residual = dict(id='remaining', outcome='Stopped without a recorded digestive event',
                    table='derived', p_published='', n_drug=N, n_placebo=M, fisher_p='')
    for arm in ('drug','placebo'):
        residual[arm] = int(by_id['stop'][arm])-int(by_id['gi'][arm])
        if residual[arm] < 0:
            raise ValueError('GI must be nested in total')
    rows.append(residual)
    for r in rows:
        a,b = int(r['drug']),int(r['placebo'])
        d,l,u = difference(a,b)
        r.update(drug_pct=100*a/N, placebo_pct=100*b/M, per1000=1000*d,
                 lower=1000*l, upper=1000*u, crude_rr=(a/N)/(b/M))
    return rows


if __name__=='__main__':
    data = calculate()
    with (ROOT/'results.csv').open('w',newline='',encoding='utf8') as f:
        writer = csv.DictWriter(f,fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    for r in data:
        print(r['id'], *(round(r[k],3) for k in ('per1000','lower','upper')),r['fisher_p'])
    print('GI share of excess:',data[4]['per1000']/data[3]['per1000'])
