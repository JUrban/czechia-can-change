"""Combine only the explicitly priced staff resources. Unallocated staff time has no team conversion."""
from roads import read,write,D

def combine(read):
    tests=read('scenario')
    other=read('implementation')
    local=read('municipal-pilot')
    road=read('road-staff')
    out=[]
    def add(key,title,unit,values):
        numbers=list(values)
        count=sum(n for n,amount in numbers)
        cost=sum(amount for n,amount in numbers)
        out.append([key,title,unit,count,cost,round(cost*D('1.25'),2)])
    for unit,purpose in [('hour','Core reviews and services'),('team','Procurement teams for one year')]:
        add('scenario',purpose,unit,[(int(r['units']),int(r['units'])*int(r['czk_per_unit'])) for r in tests if r['unit']==unit])
    add('implementation','Two additional trials','hour',[(int(r['unit_count'])*int(r['hours_each']),int(r['unit_count'])*int(r['hours_each'])*int(r['assumed_czk_hour'])) for r in other if r['action'].startswith('P')])
    add('municipal-pilot','One housing catchment','hour',[(D(r['units'])*D(r['staff_hours_per_unit']),int(r['amount'])) for r in local])
    for n,purpose in [('1','Regional road review'),('2','School street preparation')]:
        add('road-staff',purpose,'hour',[(int(r['units'])*int(r['hours_each']),int(r['estimated_czk'])) for r in road if r['stage']==n])
    for n,purpose in [('1','Four registration offices'),('2','Broadband grant review')]:
        add('digital-staff',purpose,'hour',[(int(r['units'])*int(r['hours_each']),int(r['estimated_czk'])) for r in read('digital-staff') if r['stage']==n])
    for n,purpose in [('1','Benefit case review'),('2','Grid and efficiency review')]:
        add('power-staff',purpose,'hour',[(int(r['units'])*int(r['hours_each']),int(r['estimated_czk'])) for r in read('power-staff') if r['stage']==n])
    add('science-staff','Research and AI review','hour',[(int(r['units'])*int(r['hours_each']),int(r['estimated_czk'])) for r in read('science-staff')])
    add('flood-staff','Flood exercise and claims','hour',[(int(r['units'])*int(r['hours_each']),int(r['estimated_czk'])) for r in read('flood-staff')])
    add('water-staff','Water and sewer review','hour',[(int(r['units'])*int(r['hours_each']),int(r['estimated_czk'])) for r in read('water-staff')])
    add('waste-staff','Municipal waste review','hour',[(int(r['units'])*int(r['hours_each']),int(r['estimated_czk'])) for r in read('waste-staff')])
    return out

if __name__=='__main__':
    write('portfolio','source activity unit units amount_czk price_stress_czk',combine(read))
