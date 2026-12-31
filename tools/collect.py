"""Fetch the declared public sources for inspection. Cache bodies outside Git."""
import csv, subprocess, hashlib, sys, json, concurrent.futures, re
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urljoin
from lxml import html
cache = Path(".cache")
cache.mkdir(exist_ok=True)
def extract(key, url):
    body = (cache/key).read_bytes()
    if not body.strip():return 'Empty response, exclude from evidence'
    if url.endswith(('.csv','.csv.gz','.xlsx','.xls','.zip')) or body.startswith((b'PK',b'\xd0\xcf\x11\xe0')):
        return 'data'
    if body.startswith(b'\x89PNG'):return 'PNG'
    if body.startswith(b'\xff\xd8\xff'):return 'JPEG'
    if body.startswith(b'%PDF'):
        subprocess.run(["pdftotext","-layout",cache/key,cache/(key+".txt")],check=True,capture_output=True)
        return 'PDF'
    if body.lstrip()[:1] in (b'{',b'['):
        return "JSON"
    try:
        tree=html.fromstring(body.decode('utf8'))
    except (UnicodeDecodeError,ValueError):
        tree=html.fromstring(body.decode('cp1250')) if 'psp.cz' in url else html.fromstring(body)
    # The MND site distributes its public accordion article as length-prefixed HTML.
    # Limit extraction to the article for the three reviewed pages.
    if key in {'SGMH','SGNFC','SGHEAT'}:
        parts=[]
        for t in tree.xpath('//script/text()'):
            if t.startswith('self.__next_f.push('):
                block=json.loads(t[len('self.__next_f.push('):-1])
                if len(block)>1 and isinstance(block[1],str):parts.append(block[1])
        payload=''.join(parts).encode()
        record=re.search(rb'\n28:T([a-f0-9]+),',payload)
        if record:
            article=payload[record.end():record.end()+int(record[1],16)].decode()
            if 'accordion' in article.lower():
                tree=html.fragment_fromstring(article,create_parent='div')
    # MOE renders these student guidance tables from one length-delimited HTML block.
    if key=='EDSGEXP':
        data=b''.join(json.loads(s[19:-1])[1].encode() for s in tree.xpath('//script/text()')
                      if s.startswith('self.__next_f.push([1,'))
        items=[data[m.end():m.end()+int(m[1],16)].decode() for m in re.finditer(rb'\n[0-9a-f]+:T([0-9a-f]+),',data)]
        body=next(t for t in items if 'more-demanding-2024' in t)
        tree=html.fragment_fromstring(body,create_parent='div')
    def clean(e):
        return " ".join(e.text_content().split())
    for item in tree.xpath('//script|//style|//svg|//footer|//noscript'):
        item.drop_tree()
    (cache/(key+".links")).write_text('\n'.join(clean(a)[:110]+" "+urljoin(url,a.get('href')) for a in tree.xpath('//a[@href]')))
    for e in tree.xpath('//p|//div|//h1|//h2|//h3|//h4|//li|//tr|//br|//section|//article'):
        e.tail = '\n'+(e.tail or '')
        if e.tag in ('div','section','article','li','p'):
            e.text='\n'+(e.text or '')
    (cache/(key+".txt")).write_text('\n'.join(' '.join(t.split()) for t in tree.text_content().splitlines() if t.strip()))
    return tree.xpath('string(//title)')[:120].strip()
# Public Education Ministry yearbook uses a table selector rather than separate URLs.
yearbook_tables={'KIRAGE':'B1.19.1','KIRFIN':'B1.18.1','KIRTYPE':'B1.19.2','KIRGIRL':'B1.19.1a',
                 'OFC31':'C1.3.1','OFC32':'C1.3.2'}
def fetch(pair):
    key, url = pair
    assert re.fullmatch('[A-Za-z0-9_-]+',key) and url.startswith('https://')
    dest=cache/key
    metadata=cache/(key+".meta")
    if metadata.exists() and json.loads(metadata.read_text())['url'] != url:
        raise ValueError(f'ID {key} has a different URL in this cache. Assign a new ID.')
    if not metadata.exists() or not dest.exists():
        params=[]
        if key in yearbook_tables:
            assert url=='https://statis.msmt.gov.cz/rocenka/rocenka.asp'
            params=['--data','tab='+yearbook_tables[key]]
        limit = '275000000' if key in ('F24','MERAD25') else '75000000'
        timeout, retry = '130', '150'
        if key in ('BID179','BID190'):  # TenderNed OpenData workbooks
            assert url.startswith('https://www.tenderned.nl/cms/sites/default/files/')
            params.append('--http1.1')
            limit, timeout, retry = '110000000', '510', '525'
        p = subprocess.run(['curl','-sSL',*params,'--max-time',timeout,'--retry-max-time',retry,
                            '--max-filesize',limit,'--proto','=https','--retry','1','-o',
                            dest.with_suffix('.part'),'-w','%{http_code} %{url_effective}',url],
                           capture_output=True,text=True)
        if p.returncode or not p.stdout.startswith('200 '):
            print(key,p.stdout,p.stderr.strip(),flush=True)
            return
        dest.with_suffix('.part').replace(dest)
        metadata.write_text(json.dumps(dict(url=url,final=p.stdout[4:],date=datetime.now(timezone.utc).date().isoformat(),sha256=hashlib.sha256(dest.read_bytes()).hexdigest())))
    print(key, dest.stat().st_size, extract(key,json.loads(metadata.read_text())['final']),flush=True)
if __name__=="__main__":
    with open(sys.argv[1]) as input_file:
        jobs = [line.strip().split(maxsplit=1) for line in input_file if line.strip() and not line.startswith('#')]
    if len(dict(jobs))!=len(jobs):
        raise ValueError('Duplicate ID in acquisition list')
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        list(pool.map(fetch,jobs))
