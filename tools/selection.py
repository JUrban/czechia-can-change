"""Replay the published eligible-cost table with the call's field and tie rules."""
from roads import read
from decimal import Decimal as D
from power import save
from itertools import groupby

def test(data, *, points=210, cap=12200000000, fields=True):
    # Hold the 52 positively recommended applications and all eligible budgets fixed.
    candidates=[dict(r) for r in data if r['recommended']=='1']
    ai,=[r for r in candidates if r['id_suffix']=='0004582']
    ai['final_points']=str(points)
    def score(p):return int(p['final_points'])
    def cost(p):return D(p['approved_eligible_czk'])
    chosen=[]
    if fields:
        for i,k in enumerate([2,2,2,1,1,1],1):
            sector=sorted([p for p in candidates if int(p['ford'])==i],key=score,reverse=True)
            if sector:
                floor=score(sector[min(len(sector),k)-1])
                chosen.extend(p for p in sector if score(p)>=floor)
    rest=sorted((p for p in candidates if p not in chosen),key=score,reverse=True)
    total=sum(map(cost,chosen))
    assert total<=cap
    failed=[]
    for points_here,block in groupby(rest,score):
        group=list(block)
        size=sum(map(cost,group))
        if total+size>cap:
            failed=[points_here,len(group),size]
            break
        chosen.extend(group)
        total+=size
    previous={p['id_suffix'] for p in candidates if p['decision'] in ('field','general')}
    now={p['id_suffix'] for p in chosen}
    if fields and points==210 and cap==12200000000:
        assert previous==now and total==D('12173563996.37')
    return [int(fields),points,cap,len(chosen),total,cap-total,int(ai in chosen),*failed,' '.join(sorted(previous-now)),' '.join(sorted(now-previous))]

def replay():
    raw=read('science-opjak')
    return [test(raw,points=x) for x in (210,231,232,233,234,244)]+[test(raw,fields=False),test(raw,cap=8000000000)]
if __name__=='__main__':
    save('science-selection','field_rule ai_score budget_czk count used_czk left_czk ai_selected blocked_score blocked_count blocked_czk out_vs_final in_vs_final',replay())
