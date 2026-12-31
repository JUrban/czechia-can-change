"""Copy a checked edition into a versioned folder without deploying it."""
import hashlib
from pathlib import Path
import re, shutil, subprocess as sp, tempfile, zipfile

def run(*args, cwd='.'):
    return sp.run(args, cwd=cwd, check=True, stdout=sp.PIPE, text=True).stdout.strip()

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

if __name__=='__main__':
    version=re.search(r"^version='([0-9.]+)'",Path('tools/build.py').read_text(),re.M)[1]
    tag='v'+version
    assert not run('git','status','--porcelain'), 'Commit source changes first.'
    assert run('git','rev-parse','HEAD')==run('git','rev-list','-n','1',tag)
    print(run('python3','tools/validate.py'))
    root=Path('output')
    dest=root/tag
    assert not dest.exists(), f'Preserve {dest} and create a new revision.'
    with tempfile.TemporaryDirectory(dir=root) as directory:
        work=Path(directory)
        bundle=work/'czechia-handbook.bundle'
        archive=work/'czechia-handbook-source.zip'
        run('git','bundle','create',str(bundle),'refs/heads/main','--tags','HEAD')
        run('git','bundle','verify',str(bundle))
        run('git','archive','--format=zip','--prefix=czechia-handbook/','-o',str(archive),'HEAD')
        with zipfile.ZipFile(archive) as z:
            assert z.testzip() is None
            assert z.read('czechia-handbook/README.md')==Path('README.md').read_bytes()
        restored=work/'restored'
        run('git','clone','--quiet',str(bundle),str(restored))
        assert run('git','rev-parse','HEAD',cwd=restored)==run('git','rev-parse','HEAD')
        assert run('git','branch','--show-current',cwd=restored)=='main'
        run('git','fsck','--full',cwd=restored)
        run('python3','tools/build.py','--html-only',cwd=restored)
        for file in (restored/'site').rglob('*'):
            if file.is_file():
                assert sha(file)==sha(file.relative_to(restored)),file
        print('Restored history, rebuilt HTML and matched packaged evidence.')
        release=work/'release'
        release.mkdir()
        for file in (archive,bundle,root/'github-pages.zip',root/'pdf/handbook.pdf',root/'pdf/proc-cesko.pdf',root/'pdf/why-czechia.pdf',root/'pdf/lide.pdf',root/'pdf/leaders.pdf',root/'pdf/rizeni.pdf',root/'pdf/permits.pdf',root/'pdf/tym.pdf',root/'pdf/lab.pdf',root/'pdf/hlasovani.pdf',root/'pdf/vote.pdf',root/'pdf/pacientka.pdf',root/'pdf/patient.pdf',root/'pdf/lhuta.pdf',root/'pdf/deadline.pdf',root/'pdf/hodnoceni.pdf',root/'pdf/rating.pdf',root/'pdf/kurz.pdf',root/'pdf/course.pdf',root/'pdf/cesta.pdf',root/'pdf/journey.pdf',root/'pdf/svedek.pdf',root/'pdf/witness.pdf',root/'pdf/mez.pdf',root/'pdf/strip.pdf',root/'pdf/nastupci.pdf',root/'pdf/successors.pdf',root/'pdf/paty-tyden.pdf',root/'pdf/week-five.pdf',root/'pdf/soutez.pdf',root/'pdf/bids.pdf',root/'pdf/pytlik.pdf',root/'pdf/orders.pdf',root/'pdf/patek.pdf',root/'pdf/friday.pdf',root/'pdf/dopis.pdf',root/'pdf/letter.pdf'):
            shutil.copy(file,release/file.name)
        (release/'SHA256SUMS').write_text(''.join(f'{sha(f)}  {f.name}\n' for f in sorted(release.iterdir())))
        release.rename(dest)
        for file in [archive,bundle]:
            shutil.copy(file,root/file.name)
    print(tag,run('git','rev-parse','--short','HEAD'),run('git','rev-list','--count','HEAD'),'commits')
