"""Illustrative local staff budget and sensitivity to works cost. No official rates."""
from roads import write,D

def model():
    inputs=[
        ('1','Reconcile regional inspection records',88,1,800),
        ('1','Resolve complex files',12,3,1000),
        ('1','Regional engineering and finance sign-off',2,8,1100),
        ('2','Two street sites, four waves, two staff per site',16,4,650),
        ('2','Engineering and accessibility check',2,12,1100),
        ('2','Legal and traffic procedure',1,20,1100),
        ('2','Evaluation and public report',1,20,900)]
    write('road-staff','stage work units hours_each rate_czk estimated_czk',[list(r)+[r[2]*r[3]*r[4]] for r in inputs])
    pv=[]
    for capex in (3000000,3750000):
        for years in (5,10):
            for pct in (0,3,5):
                rate=D(pct)/100
                factor=sum(1/(1+rate)**t for t in range(1,years+1))
                fixed=120000
                spend=capex+fixed*factor
                annual=spend/factor
                pv.append([capex,fixed,years,pct,round(spend,2),round(annual,2),round(annual/81500000,6)])
    write('road-option','capital_czk upkeep_czk_per_year years real_pct pv_czk annual_equivalent_czk annual_fatality_equivalent',pv)
if __name__=='__main__':model()
