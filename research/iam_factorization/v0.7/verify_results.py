"""Check benchmark factors against independently certified input witnesses.
Keep every unsuccessful budget result in the result table."""
import csv,json
from pathlib import Path
from rough_inputs import check as check_initial
from rough_gap import check as check_gap
def main():
    check_initial()
    inputs=json.load(open('rough_inputs.json'))
    gap=json.load(open('rough_gap_input.json'));check_gap(gap);inputs.append(gap)
    known={r['N']:(r['p'],r['q']) for r in inputs}
    files=[Path(m+'_results.json') for m in ('atlas','paired','promise','brent','recovery')]
    files += [Path('gap_'+m+'.json') for m in ('atlas','paired','promise','brent')]
    rows=[]
    for f in files:
        if not f.exists():continue
        data=json.load(f.open())
        if isinstance(data,dict):data=[data]
        for r in data:
            if r['status']=='FOUND':
                assert [tuple(z) for z in r['factors']]==[known[r['N']]]
                assert known[r['N']][0]*known[r['N']][1]==r['N']
            else:assert r['status'].startswith('UNKNOWN') and not r['factors']
            rows.append(dict(dataset='gap' if f.name.startswith('gap_') else 'initial',
                             **{k:r.get(k) for k in ('k','trial','N','mode','status','Q','checks','indexed_span','windows','waves','steps','elapsed_s')},
                             p=r['factors'][0][0] if r['factors'] else None,q=r['factors'][0][1] if r['factors'] else None))
    for d in ('smooth_controls.json','gap_smooth_controls.json'):
        for r in json.load(open(d)):
            assert r['status']=='NO_FACTOR_STAGE1' and all(z['gcd']==1 for z in r['logs'])
    with open('results.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print('PASS:',sum(r['status']=='FOUND' for r in rows),'factorization results verified;',sum(r['status']!='FOUND' for r in rows),'unknown outcomes retained; 14 recorded stage-one no-factor outcomes')
if __name__=='__main__':main()
