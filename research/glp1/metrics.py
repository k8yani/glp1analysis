"""Format only after calculation. Reference-only study findings retain their citations."""
def metrics(rows):
    data = {r['id']: r for r in rows}
    m, stop, gi, rest = (data[k] for k in ('mace','stop','gi','remaining'))
    if not (m['per1000'] < 0 and stop['per1000'] > 0 and
            gi['per1000'] > stop['per1000']/2 and rest['lower'] < 0 < rest['upper']
            and rest['per1000'] > 0 and data['serious']['per1000'] < 0):
        raise ValueError('Direction or interval changed. Reassess interpretation before release.')
    return dict(data, total=m['n_drug']+m['n_placebo'], gap=-m['per1000']/10,
                share=100*gi['per1000']/stop['per1000'],
                fraction=100*int(gi['drug'])/int(stop['drug']), below=-rest['lower'],
                pancreatitis=sum(int(data['pan'][k]) for k in ('drug','placebo')))
