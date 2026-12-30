"""Local tariff schedules, quality summaries and bounded scenarios. No exchange rate comparison."""
from power import save
from decimal import Decimal as D, ROUND_HALF_UP

def cents(v):
    return v.quantize(D('0.01'),rounding=ROUND_HALF_UP)

def cases():
    brno=[
        ['UBV26',2026,'water','23.395625','1080.786822','244.365624','336.806238','37.758009','47.81','53.55'],
        ['UBV27',2027,'water','23.753406','1218.525571','366.880615','348.146309','37.792072','52.89','59.24'],
        ['UBV26',2026,'sewer','27.012670','1284.684343','392.317252','585.421044','81.076251','50.56','56.63'],
        ['UBV27',2027,'sewer','27.149660','1432.194940','506.264903','605.405068','81.398605','55.75','62.44']]
    save('water-brno','source year service volume_m_m3 own_cost_m bought_m rent_m profit_m net gross',brno)
    # Enter the supplier's published VAT-inclusive rates, preserving its rounding.
    rates=[
        ['UPVC','Praha',2026,'CZK','77.87','79.34','0','0','0','0','0','0','0'],
        ['UPVC','Praha',2027,'CZK','81.36','82.45','0','0','0','0','0','0','0'],
        ['UBV26','Brno',2026,'CZK',brno[0][-1],brno[2][-1],'0','0','0','0','0','0','0'],
        ['UBV27','Brno',2027,'CZK',brno[1][-1],brno[3][-1],'0','0','0','0','0','0','0'],
        ['URK6','Rychnov nad Kněžnou',2026,'CZK','45.90','45.12','0','0','0','0','0','0','0'],
        ['URK7','Rychnov nad Kněžnou',2027,'CZK','47.82','47.02','0','0','0','0','0','0','0'],
        ['UDWMT+UDAG+UDM','Amsterdam',2026,'EUR','1.18','0','90.55','0.437','0.09','186.85','92.79','0','0'],
        ['UDWMT+UDAG+UDM','Amsterdam',2027,'EUR','1.45','0','89.10','0.537','0.09','200.15','96.54','0','0'],
        ['WAPUBI+WAPUBP+USSG','Singapur',2025,'SGD','3.24','0','0','0','0.09','0','0','40','4.39']]
    save('water-rates','sources city tariff_year currency first sewer fixed bol tax board unit threshold upper',rates)
    bills=[]
    for _,city,year,cur,*numbers in rates:
        first,sewer,fixed,bol,tax,board,unit,cap,upper=map(D,numbers)
        for people in [1,2]:
            for annual,peak in [(36,3),(100,10),(120,10),(120,60),(300,25)]:
                excess=max(D(peak)-cap,0) if cap else D(0)
                assert (annual-peak)/11<=peak
                utility=(annual*(first+sewer+bol)+fixed+excess*(upper-first))*(1+tax)
                levy=board+unit*(1 if people==1 else 3)
                bills.append([city,year,cur,people,annual,peak,excess,cents(utility),cents(levy),cents(utility+levy)])
    save('water-bills','city tariff_year currency residents annual_m3 peak_m3 excess_m3 utility board total',bills)
    quality=[
        ['WASZ4',2024,'<=5000',3903,26046,1027892,614396,1785,305436,4702],
        ['WASZ4',2024,'>5000',279,13022,449379,214642,147,179523,613],
        ['WASZ5',2025,'<=5000',3925,25710,1068989,658526,1300,307088,3907],
        ['WASZ5',2025,'>5000',272,12512,439971,211015,107,176787,593]]
    for r in quality:
        r.extend([cents(D(10000)*r[i+1]/r[i]) for i in [6,8]])
    save('water-quality','source year zone_people zones samples results nmh_tests nmh_over mh_tests mh_over nmh_per_10000 mh_per_10000',quality)
    work=[['Owner accounts',4,12,700],['Operator and engineer',4,16,950],
          ['Regional public health liaison',4,4,850],['Price and data checks',2,16,900],
          ['Household interviews and notices',4,6,700]]
    save('water-staff','activity units hours_each assumed_czk_hour estimated_czk',[r+[r[1]*r[2]*r[3]] for r in work])
if __name__=='__main__':cases()
