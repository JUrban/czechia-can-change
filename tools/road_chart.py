"""A print-safe longitudinal comparison with optional local date controls on screen."""
import json
from decimal import Decimal as D

def chart(burden):
    groups=[('CZE','yearbook','Czechia','#132d41',''),('NLD','national','Netherlands, CBS','#a13d26',''),
            ('NLD','CARE','Netherlands, CARE','#a13d26','6,5'),('SGP','police','Singapore','#00675f','')]
    src={(r['country'],r['series'],int(r['year'])):[int(r['deaths']),int(r['population'])] for r in burden}
    years=range(2019,2026)
    series=[[src[c,s,i] for i in years] for c,s,*_ in groups]
    def y(v):return round(242-3.4*float(v),2)
    def x(i):return 42+72*i
    parts=['''<figure class="road-chart"><figcaption>Road deaths per million people, 2019–25</figcaption>
        <svg viewBox="0 0 640 276" role="img" aria-labelledby="rc-title rc-desc">
        <title id="rc-title">Czech rates declined while Dutch coverage changes the gap</title>
        <desc id="rc-desc">Czechia fell from 57.9 to 43.7. Dutch national data rose from 38.1 to 42.0 and the police series stayed near 34. Singapore rose from 20.7 to 24.4 after a dip in 2020.</desc>
        <g font-size="13" fill="#132d41">''']
    for n in range(0,61,10):
        parts.append(f'<path d="M37 {y(n)} H484" stroke="#cad6d8"/><text x="28" y="{y(n)+5}" text-anchor="end">{n}</text>')
    for i,year in enumerate(years):
        parts.append(f'<text x="{x(i)}" y="264" text-anchor="middle">{year}</text>')
    for j,((_,_,name,col,dash),numbers) in enumerate(zip(groups,series)):
        points=[(x(i),y(n*1000000/p)) for i,(n,p) in enumerate(numbers)]
        pts=' '.join(f'{u},{v}' for u,v in points)
        attr=f'stroke-dasharray="{dash}"' if dash else ''
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.7" {attr}/>')
        for u,v in points:
            parts.append(f'<circle cx="{u}" cy="{v}" r="3.3" fill="{col if not dash else "white"}" stroke="{col}" stroke-width="1.5"/>')
        pos=points[-1][1]+[-15,6,1,1][j]
        label=name.replace("Netherlands, ","NL · ")
        parts.append(f'<path d="M479 {points[-1][1]} L500 {pos}" fill="none" stroke="{col}"/><text x="505" y="{pos+4}" font-weight="600" fill="{col}">{label}</text>')
    parts.append('</g></svg></figure>')
    def options(year):
        return ''.join(f'<option value="{i}"'+(' selected' if i==year else '')+f'>{i}</option>' for i in years)
    parts.append(f'''<div hidden id="period-picker"><label>From <select id="start-year">{options(2023)}</select></label>
        <label>To <select id="end-year">{options(2025)}</select></label>
        <button id="recent" type="button">Latest three years</button></div>
        <div class="scroll"><table id="periods"><thead><tr><th>Series</th><th>Deaths</th><th>Person-years</th><th>Per million</th></tr></thead><tbody>''')
    for (_,_,name,col,_),rows in zip(groups,series):
        n,p=map(sum,zip(*rows[-3:]))
        parts.append(f'<tr><td>{name}</td><td>{n:,}</td><td>{p:,}</td><td>{D(n)*1000000/p:.1f}</td></tr>')
    parts.append('''</tbody></table></div><p id="period-result" aria-live="polite">2023–25 · The Czech rate was 5.8 above the Dutch national rate per million person-years.</p>''')
    return ''.join(parts),json.dumps(series,separators=(',',':'))
