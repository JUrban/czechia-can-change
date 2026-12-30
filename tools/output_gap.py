"""PWT 11.0 comparison. Separate levels in one year from country volume indices."""
import csv
from decimal import Decimal as D
from pathlib import Path
from openpyxl import load_workbook
from math import log

cols='countrycode year pop emp avh cgdpo cgdpe rgdpo rgdpna'.split()
countries='CZE NLD SGP DNK EST SVK SVN'.split()

def subset():
    wb=load_workbook(open('.cache/CAPWT','rb'),read_only=True,data_only=True)
    lines=wb['Data'].values
    ids=next(lines)
    for row in lines:
        if row[0] in countries and row[3]>=1995:
            yield [row[ids.index(k)] for k in cols]

def save(name,head,rows):
    with open('evidence/gap-'+name+'.csv','w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(head.split())
        w.writerows(rows)

def levels(rows):
    for (c,y),row in sorted(rows.items()):
        pop,e,h,output,expend,chained,na=row
        if None in (pop,e,h,output,expend,chained,na):continue
        yield [c,y,round(output/pop,3),round(e/pop*100,3),h,round(output/(e*h),3),round(expend/pop,3),round(na/(e*h),3)]

def gaps(rows):
    for (peer,y),val in sorted(rows.items()):
        if peer=='CZE':continue
        cz=rows['CZE',y]
        if None in val+cz:continue
        for g,measure in [(3,'cgdpo'),(4,'cgdpe'),(5,'rgdpo')]:
            def split(x):
                return [x[g]/x[0],x[g]/(x[1]*x[2]),x[2],x[1]/x[0]]
            r=[a/b for a,b in zip(split(cz),split(val))]
            assert abs(r[0]-r[1]*r[2]*r[3])<D('1e-20')
            yield [peer,y,measure,*[round(x*100,4) for x in r],*[round(100*log(x),4) for x in r]]

def growth(rows):
    for c in countries:
        for start,end in [(1995,2008),(2008,2019),(1995,2019),(2019,2023),(1995,2023),(2015,2023)]:
            a,b=rows[c,start],rows[c,end]
            if None in a+b:continue
            yield [c,start,end,*[round((b[-1]/a[-1]/d-1)*100,3) for d in (b[0]/a[0],b[1]/a[1],b[1]*b[2]/a[1]/a[2])]]

def backcast(rows):
    # Hold the 2023 cross-country comparison fixed and remove later relative volume growth.
    def hourly(c,y,pos):
        r=rows[c,y]
        return r[pos]/r[1]/r[2]
    for peer in countries[1:]:
        def relative(y,pos):
            return hourly('CZE',y,pos)/hourly(peer,y,pos)
        anchor=relative(2023,3)
        for year in (1995,2008,2019):
            volume=relative(2023,-1)/relative(year,-1)
            yield [peer,year,round(100*anchor,4),round(100*volume,4),round(100*anchor/volume,4),round(100*relative(year,3),4)]

if __name__=='__main__':
    data=list(subset())
    save('inputs',' '.join(cols),data)
    rows={(c,y):[D(str(x)) if x else None for x in v] for c,y,*v in data}
    save('levels','country year per_head workers_per_100 hours_per_worker per_hour expenditure_per_head domestic_per_hour',levels(rows))
    save('ratios','peer year measure head_pct hour_pct hours_pct employment_pct log_head log_hour log_hours log_employment',gaps(rows))
    save('history','peer base_year ratio_2023 relative_volume_index implied_base_ratio contemporaneous_ppp_ratio',backcast(rows))
    save('changes','country first last per_head_pct per_worker_pct per_hour_pct',growth(rows))
