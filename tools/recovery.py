"""ŽIVEL 1 application snapshot, revision ledger and illustrative cash flows."""
from collections import defaultdict, Counter
import subprocess as sp
from power import save,sheet

def calls():
    out=[]
    for i,day in enumerate(['2024-12-20','2025-01-31','2025-04-04','2025-05-29','2025-06-25','2025-10-17','2025-11-18','2026-06-19','2026-09-07']):
        key='FZCA' if i==0 else 'FZC' if i==8 else 'FZCA'+str(i+1)
        s=' '.join(sp.check_output(['pdftotext','-layout','.cache/'+key,'-']).decode().split())
        a=s.split('Výše alokace pro tuto výzvu je ')[1].split(' Kč')[0]
        b=s.split('Ukončení příjmu žádostí ')[1]
        dates={'31. prosince 2025':'2025-12-31','31. prosince 2026':'2026-12-31','7. října 2026':'2026-10-07'}
        deadline,=[v for k,v in dates.items() if b.startswith(k)]
        assert '100 tis. Kč a horní na jednu žádost 500 mil. Kč' in s
        assert 'pro jednoho žadatele není limitován' in s
        out.append([key,day,deadline,int(a.replace(' ','')),100000,500000000])
    save('flood-call','source version intake_until allocation_czk per_request_min_czk per_request_max_czk',out)

def requests():
    data=[]
    for s in sheet('FZL'):
        for i,r in enumerate(s.values,1):
            if i<3 or not any(r):continue
            n,j,who,title,region,amount=r[:6]
            assert int(amount)==amount and all(r[:6])
            data.append([s.title,i,n,j,who,title,region,int(amount),int(not 100000<=amount<=500000000)])
    titles=Counter((r[4],r[5]) for r in data)
    save('flood-recovery','sheet excel_row number application applicant title region requested_czk outside_range same_label_title_count',
        [r+[titles[(r[4],r[5])]] for r in data])
    for column,name in [(4,'applicant'),(6,'region')]:
        groups=defaultdict(list)
        for r in data:groups[(r[0],r[column])].append(r[7])
        out=sorted([[s,key,len(v),sum(v),max(v)] for (s,key),v in groups.items()],key=lambda r:(r[0],-r[3],r[1]))
        save('flood-'+name,'sheet '+name+' requests requested_czk largest_czk',out)
        print(out if column==6 else [sum(r[3] for r in out[:n]) for n in (5,10)])
    print(len(data),len(titles),Counter(titles.values()))

def illustration():
    costs=[('Municipal logs',4,14,700),('District exercises',2,24,850),('Utility continuity',2,12,900),
           ('Grant review',2,18,950),('Accessible warning test',4,8,750),('Independent check',1,20,1100)]
    save('flood-staff','activity units hours_each assumed_czk_hour estimated_czk',[[k,n,h,p,n*h*p] for k,n,h,p in costs])
    thresholds=[]
    cases=[]
    detail=[]
    for pop,rate,cap in [(3000,90,100),(3001,80,95),(10001,70,90)]:
        grant=20000000*rate//100
        share=20000000-grant
        for net in [16000000,15999999]:
            thresholds.append([pop,rate,cap,net,share,int(4*share>net),grant,share+2000000])
        for lag in (1,4):
            cash=peak=0
            dates=(1,4,7,10)
            for m in range(0,11+lag):
                spend=2000000 if m==0 else 5000000 if m in dates else 0
                paid=grant//4 if m-lag in dates else 0
                cash+=spend-paid
                peak=max(cash,peak)
                detail.append([pop,lag,m,spend,paid,cash])
            assert cash==22000000-grant
            cases.append([pop,rate,lag,peak,cash,peak-cash])
    save('flood-threshold','population rate_pct possible_cap_pct budget_net_czk own_eligible_czk above_quarter base_grant_czk total_local_czk',thresholds)
    save('flood-cash','population rate_pct lag_months peak_outflow_czk final_cost_czk excess_czk',cases)
    save('flood-month','population lag_months month paid_czk received_czk cumulative_outflow_czk',detail)
    print(sum(n*h for k,n,h,p in costs),sum(n*h*p for k,n,h,p in costs))
if __name__=='__main__':
    calls()
    requests()
    illustration()
