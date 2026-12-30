"""Verify collection manifests, or regenerate them from the reviewed CSV files with --write."""
import csv, sys
from pathlib import Path

def manifests(write=False):
    with open('evidence/sources.csv') as f:
        references=list(csv.DictReader(f))
    with open('evidence/raw-inputs.csv') as f:
        raw=list(csv.DictReader(f))
    assert len(set(r['id'] for r in references))==len(references)
    source_lines=[]
    for r in references:
        fields=[r[k] for k in ('id','title','locator')]
        assert all('|' not in field and '\n' not in field for field in fields)
        source_lines.append('|'.join(fields))
    unique={}
    for r in references+raw:
        key=r['id']
        url=r.get('fetch_url',r['url'])
        assert url.startswith('https://') and '\n' not in url
        assert unique.setdefault(key,(url,r['sha256']))[1]==r['sha256'],key
    for name,lines in [('research/sources.txt',source_lines),
                       ('evidence/reviewed-inputs.txt',[k+' '+url for k,(url,_) in unique.items()])]:
        path=Path(name)
        expected='\n'.join(lines)+'\n'
        if write:path.write_text(expected)
        assert path.read_text()==expected,'Stale '+name+' — check CSVs, then run python3 tools/manifest.py --write'
    print(len(references),'citations and',len(unique),'unique acquisition entries matched.')

if __name__=='__main__':
    assert sys.argv[1:] in ([],['--write'])
    manifests('--write' in sys.argv)
