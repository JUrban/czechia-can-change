"""Conditional lower bounds, preserving unreported cells in the regional overlap table."""
import pymupdf
from math import ceil
from power import save

def minimum(counts,n):
    # For any k years, a municipality in fewer than two can contribute at most one
    # presence. Each multiply-counted place can add at most k-1 further presences.
    c=sorted((int(x) for x in counts if x!=''),reverse=True)
    return [max(c),max([0]+[ceil((sum(c[:k])-n)/(k-1)) for k in range(2,len(c)+1)])]

def extract():
    d=pymupdf.open('.cache/F24')
    def data(i):
        table,=d[i-1].find_tables().tables
        return table.extract()
    def amount(x):return int(x.replace(' ',''))*1000
    region=[[key,int(n),amount(v)] for key,n,v in data(288)[1:12]]
    assert sum(r[2] for r in region)==58891842000
    save('flood-impact','territory municipalities estimate_czk',region)
    places=[[name,amount(v),orp,area] for name,v,orp,area in data(289)[1:]]
    save('flood-places','place estimate_czk orp region',places)
    entries=[]
    for name,n,*past in data(406)[2:-1]:
        assert len(past)==5
        entries.append([name,n,*past,*minimum(past,int(n)),*minimum(past[:-1],int(n))])
    save('flood-history','region in_2024 in_2013 in_2010 in_2009 in_2006 in_1997 at_least_one at_least_two one_post_1997 two_post_1997',entries)
    print([sum(int(r[i] or 0) for r in entries) for i in range(1,11)])
if __name__=='__main__':extract()
