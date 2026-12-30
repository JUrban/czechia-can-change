"""Portfolio, longitudinal and sensitivity checks derived from anonymous water returns."""
from power import save
from roads import read
from decimal import Decimal as D
def build(read):
    groups={}
    items={}
    for v in read('water-returns'):
        k=v['source']
        for field in list(v)[8:]:
            if field!='printed_over' and v[field]!='':v[field]=D(v[field])
        groups.setdefault(k,[]).append(v)
        items[k,v['row']]=v
    def totals(rows,*cols):return [sum(v[t] for v in rows) for t in cols]
    outcomes=[]
    stress=[]
    reach=[]
    for k,g in groups.items():
        def aggregate(z,label):
            risky=[r for r in z if r['short_k']>0]
            exceed=[r for r in z if r['price']>r['limit']]
            scenario=[r for r in z if r['theoretical']>r['limit']]
            out=[k,label,len(z),*totals(z,'people','assets_k','minimum_k','model_k'),len(risky),*totals(risky,'assets_k','short_k'),
                 len(exceed),*totals(exceed,'people'),len(scenario),*totals(scenario,'people'),sum(r['printed_over']=='ANO' for r in z),
                 *totals(z,'km'),*(totals(z,'renewed_km','since_2020_km') if len(k)==3 else ['',''])]
            outcomes.append(out)
        aggregate(g,'all')
        for s in ('I','II','III','IV','V','VI'):aggregate([r for r in g if r['owner_band']==s],s)
        for tag in sorted(set(r['model'] for r in g)):aggregate([r for r in g if r['model']==tag],tag)
        for factor in (100,110,120,140):
            gaps=[max(0,r['minimum_k']*factor/100-r['model_k']) for r in g]
            stress.append([k,factor,sum(v>0 for v in gaps),sum(gaps),sum(r['assets_k'] for r,gap in zip(g,gaps) if gap>0)])
        if k.startswith('WAV'):
            good=[r for r in g if 0<=r['lost_k']<=r['unbilled_k']<=r['input_k'] and r['input_k']>0 and r['km']>0]
            for label,b in [('all',g),('ordered',good)]:
                reach.append([k,label,len(b),*totals(b,'input_k','unbilled_k','lost_k','km')])
    panel=[]
    for k in ('WAV','WAK'):
        for strict in (0,1):
            pairs=[(items[r['source_before'],r['row_before']],items[k,r['row_after']]) for r in read('water-pairs')
                     if r['source_after']==k and int(r['no_overlap'])>=strict]
            a,b=zip(*pairs)
            matrix=[sum((x['short_k']>0)==i and (y['short_k']>0)==j for x,y in pairs) for i,j in [(0,0),(0,1),(1,0),(1,1)]]
            panel.append([k,strict,len(a),*matrix,*totals(a,'assets_k','short_k'),*totals(b,'assets_k','short_k'),
                        sum(x['short_k']>0 and y['short_k']>0 and y['theoretical']>y['limit'] for x,y in pairs)])
    return {'water-summary':('source group records people assets_k minimum_k model_k below assets_below_k short_k price_over people_price_over scenario_over people_scenario_over printed_over km renewed_km since_2020_km',outcomes),
            'water-stress':('source minimum_index below short_k baseline_assets_below_k',stress),
            'water-balance':('source filter records input_k unbilled_k lost_k km',reach),
            'water-panel':('source_after strict pairs adequate_both newly_below left_below below_both assets_before_k short_before_k assets_after_k short_after_k below_both_scenario_over',panel)}
if __name__=='__main__':
    for name,(fields,rows) in build(read).items():save(name,fields,rows)
