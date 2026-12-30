"""Price schedules, geography and empty review templates. The input PDFs are public contracts."""
from pathlib import Path
from decimal import Decimal as D
import re, json, csv, sys
from roads import write,read,cache

cases=[
 ('RMSK','P','Moravian-Silesian region','Regional manager','Inspection','Hand over by 30 Nov 2025','pp. 2–7, 11–12'),
 ('ROLO','P','Olomouc','ŘSD','Inspection','Draft within 10 weeks of effect, final within 2 weeks of discussing consolidated comments','pp. 2–4, 11'),
 ('RJIH','P','South Moravia','ŘSD','Inspection','60 days from call by authority','pp. 2, 4–5'),
 ('RVYS','T','Vysočina','ŘSD','Inspection','Draft within 40 days of effect','Lhůta pro dodání'),
 ('RCB','T','České Budějovice','ŘSD','Inspection','3 months from effect, final within 2 weeks of comments','Dokončení'),
 ('RZLK','T','Zlín','ŘSD','Inspection','100 days after written call delivered','Lhůty pro dodání'),
 ('RMOST','T','Ústí','ŘSD','Inspection','Draft within 12 weeks of effect, final within 2 weeks of discussing consolidated comments','Termíny plnění'),
 ('RPILS','P','Plzeň','Local','Detailed design','','pp. 1, 3'),
 ('RHOD','P','Hodonín','Local','Permanent traffic signing','','pp. 1–2'),
 ('RBENE','P','Benešov','Local','Road and footway works','','pp. 2–3')]
def amount(text):return D(''.join(text.split()).replace(',','.'))
def parse():
    log=[]
    for base,kind,district,client,output,deadline,pages in cases:
        k=base+kind+'1'
        detail=(cache/(base+'.txt')).read_text().splitlines()
        def find(prefix):return next(r[len(prefix):] for r in detail if r.startswith(prefix))
        v=find('ID Verze: ')
        day,no=find('Uzavřena ').split(', číslo smlouvy ')
        urls=(cache/(base+'.links')).read_text().splitlines()
        record=next(l.split()[1] for l in urls if l.startswith('https://smlouvy.gov.cz/smlouva/'+v+' '))
        attachment=next(l.split()[-1] for l in urls if l.startswith('Originál '))
        pub=amount(find('Cena s DPH: ').split(' Kč')[0])
        net=amount(find('Cena bez DPH: ').split(' Kč')[0]) if base!='RBENE' else D('4321645.56')
        contract={'RBENE':'5229191.13','RHOD':'181364.00','RMSK':'1178697.30'}.get(base,str(pub))
        log.append([k,base,find('ID smlouvy '),v,day,no,district,client,output,net,contract,pub,deadline,pages,
                    'PDF' if kind=='P' else 'Text mirror',record,attachment])
    write('road-orders','source metadata registry version signed reference area buyer_type scope net_czk document_gross_czk register_gross_czk delivery locator access official_record official_attachment',log)
    pages=(cache/'RMSKP1.txt').read_text().split('\f')
    prices='\n'.join(pages[3:7])
    annex='\n'.join(pages[10:12])
    triplets=re.findall(r'(\d+,\d+)\s*[-–]\s*(\d+,\d+)\s+(\d+,\d+)',annex)
    routes=re.findall(r'III?/\d+',annex)
    assert routes==re.findall(r'III?/\d+',prices)
    lengths=re.findall(r'(?<!\d)\d+,\d{3}\b',re.sub(r'Celkem.*','',prices))
    totals=[[amount(n) for n in line.split()[1:]] for line in prices.splitlines() if line.strip().startswith('Celkem') and len(line.split())==5]
    assert len(triplets)==len(routes)==len(lengths)==88 and len(totals)==6
    items=[]
    costs=[]
    i=0
    for (name,n),(km,net,tax,bill) in zip([('Bruntál',18),('Frýdek-Místek',15),('Karviná',2),('Nový Jičín',19),('Opava',32),('Ostrava',2)],totals,strict=True):
        assert D('0.21')*net==tax and net+tax==bill
        start=i
        for number in range(1,n+1):
            a,b,l=map(amount,triplets[i])
            assert b-a==l==amount(lengths[i])
            items.append([f'MSK-{i+1:02d}',name,number,routes[i],a,b,l,11 if i<35 else 12])
            i+=1
        assert sum(item[6] for item in items[start:])==km
        assert re.search(fr'{n} úsek[ůy], délka {str(km).replace(".",",")} km',pages[1])
        costs.append([name,n,km,net,tax,bill,round(net/n,2),round(net/km,2)])
    write('road-sections','key district number road from_km to_km length_km annex_page',items)
    write('road-districts','district sections km net_czk vat_czk gross_czk net_per_section net_per_km',costs)
def worksheet():
    cols='kod okres polozka silnice od_km do_km delka_km strana_prilohy zprava_id datum_prevzeti riziko opatreni rozhodnuti_oduvodneni gestor zdroj_financovani rozpocet_kc termin datum_dokonceni doklad kontrola_datum vysledek'
    write('kontrola-useku',cols,[list(r.values())+['']*(len(cols.split())-len(r)) for r in read('road-sections')])
if __name__=='__main__':
    if '--raw' in sys.argv:parse()
    worksheet()
