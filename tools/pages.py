"""Stage an exact checked release on the local gh-pages branch. No push or checkout."""
from pathlib import Path
from subprocess import check_output as co
import re, sys, zipfile, hashlib, os, tempfile, subprocess
if len(sys.argv)!=2 or not re.fullmatch(r'v[0-9]+[.][0-9]+[.][0-9]+',sys.argv[1]):
    sys.exit('Usage: python3 tools/pages.py vX.Y.Z')
version=sys.argv[1]
Path('tmp').mkdir(exist_ok=True)
src=Path('output',version)
with tempfile.TemporaryDirectory(dir='tmp') as tmp:
    env=dict(os.environ,GIT_INDEX_FILE=str(Path(tmp,'index').resolve()))
    def git(*args,data=None):
        return co(['git']+list(args),input=data,env=env).decode().strip()
    commit=git('rev-parse',version+'^{commit}')
    assert git('rev-parse','HEAD')==commit and not co(['git','status','--porcelain'])
    assert git('branch','--show-current')=='main'
    checks={n:h for h,n in (l.split() for l in (src/'SHA256SUMS').read_text().splitlines())}
    path=src/'github-pages.zip'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==checks[path.name]
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        assert len(names)==len(set(names))
        assert {'index.html','handbook.pdf','.nojekyll','data.zip'}<=set(names)
        assert version[1:].encode() in z.read('index.html')
        for pdf in (name for name in checks if name.endswith('.pdf')):
            assert hashlib.sha256(z.read(pdf)).hexdigest()==checks[pdf]
        for n in names:
            assert not n.startswith('/') and '..' not in n and (n=='.nojekyll' or n.split('/')[0] in ('research','evidence') or ('/' not in n and n.endswith(('.html','.pdf','.zip')))),n
            blob=git('hash-object','-w','--stdin',data=z.read(n))
            git('update-index','--add','--cacheinfo','100644',blob,n)
        tree=git('write-tree')
        ref='refs/heads/gh-pages'
        old=subprocess.run(['git','rev-parse','--verify','-q',ref],stdout=subprocess.PIPE,text=True).stdout.strip()
        assert old and old==git('rev-parse','origin/gh-pages'), 'Fetch and inspect gh-pages before preparing another edition.'
        assert git('rev-parse',old+'^{tree}')!=tree, 'Edition already staged.'
        missing=set(git('ls-tree','-r','--name-only',old).splitlines())-set(names)
        assert not missing, f'Check files that would disappear: {missing}'
        new=git('commit-tree',tree,'-p',old,'-m','Publish checked handbook '+version+' from '+commit)
        assert set(git('ls-tree','-r','--name-only',new).splitlines())==set(names)
        assert all(co(['git','cat-file','blob',new+':'+n])==z.read(n) for n in names)
        git('update-ref',ref,new,old)
        print(new,len(names),'files',commit)
