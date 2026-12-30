"""Separate historic contract quantities from prospective staff and continuity costs."""
from decimal import Decimal as D
from power import save

def scenarios():
    cuts=[('equipment','279092.14'),('laboratory','3278442.99'),('UMEA','1338200'),('administration','13054440'),('flat rate','1256512.26')]
    schedule=[6109000,9368000,12892000,11390000,9746000]
    assert sum(D(v) for _,v in cuts)==D('499997915.83')-D('480791228.44')
    assert sum(schedule)==49505000
    save('science-ledger','source project measure item amount_czk',
        [['RH313','0004582','reduction',k,D(v)] for k,v in cuts]+
        [['RXAC','25-17929X','original_schedule',2025+i,v] for i,v in enumerate(schedule)]+
        [['RLLP','LL2405',k,'contract',v] for k,v in [('recognised',20359430),('support',12215658),('gap',20359430-12215658)]])
    activities=[('Legal and access check',2,8,1100),('Two readers on 24 files',48,2,1200),
                ('Prepare redacted files',24,1,750),('Host budgets',4,5,900),
                ('Compute access review',2,8,1000),('Report and corrections',2,8,900)]
    save('science-staff','activity units hours_each assumed_czk_hour estimated_czk',
         [[a,b,c,d,b*c*d] for a,b,c,d in activities])
    save('science-bridge','teams months monthly_research_czk_per_fte monthly_support_czk_per_fte research_fte_per_team support_fte_per_team total_czk stress_czk',
        [[n,t,100000,80000,2,'0.5',n*t*240000,n*t*300000] for n in (1,4) for t in (3,6,9)])
    # Time includes review. Price the rework of an additional error separately.
    save('science-adoption','jobs baseline_min assisted_min loaded_czk_hour extra_errors rework_min fixed_czk hours_released value_less_fixed_czk',
        [[600,15,m,500,e,30,12000,600*(15-m)//60-e//2,(600*(15-m)//60-e//2)*500-12000]
        for m in (11,13,15) for e in (0,12,36)])
if __name__=='__main__':scenarios()
