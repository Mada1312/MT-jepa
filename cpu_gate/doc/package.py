from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,tempfile,os,subprocess,sys
base='JEPA-GLN-V3-CPU-'
out=Path('output')
def sha(p):
    with p.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def inventory():
    files={'reproduce.sh':Path('doc/command.sh'),'README.md':Path('doc/README.md')}
    for key in ['runs','doc','records','src','logs']:
        for p in Path(key).rglob('*'):
            if p.is_file() and '__pycache__' not in str(p):files['cpu_gate/'+str(p)]=p
    for p in Path('bin').iterdir():
        if p.is_file() and p.name not in ('work','layout.png'):files['cpu_gate/bin/'+p.name]=p
    for p in Path().glob('*.md'):files['cpu_gate/'+p.name]=p
    root=Path('../phase3')
    for pattern in ['LICENSE','PROVENANCE.md','weights.sha256','protocol.md','cert/Kernel.lean','weights/*/168.npz',
                    'runtime/*.py','frozen/conventional.py','reference/v2/eval/*.py',
                    'src/base.py','src/common.py','src/identity.py','src/languages.py','src/design.py','src/seal_holdout.py','src/verify.py','src/lean_setup.sh']:
        for p in root.glob(pattern):files['phase3/'+str(p.relative_to(root))]=p
    for leaf in ['Report-AR.html','Report-AR.pdf','Results.csv']:
        p=out/(base+leaf);files[p.name]=p
    return files
def main():
    packet=out/(base+'Evidence.zip');files=inventory()
    assert len([p for p in files if p.endswith('/168.npz')])==10
    manifest=''.join(sha(p)+'  '+k+'\n' for k,p in sorted(files.items()))
    with ZipFile(packet,'w',compression=ZIP_DEFLATED,compresslevel=5) as z:
        for k,p in sorted(files.items()):z.write(p,k)
        z.writestr('FILES.sha256',manifest)
    print('ZIP bytes and files',packet.stat().st_size,len(files)+1,flush=True)
    log=out/(base+'Verification.log')
    with tempfile.TemporaryDirectory(dir=Path('bin/work').read_text().strip()) as td,log.open('w') as f:
        with ZipFile(packet) as z:z.extractall(td)
        print('Clean extraction',sha(packet),packet.name,flush=True,file=f)
        proc=subprocess.run(['bash','reproduce.sh'],cwd=td,stdout=f,stderr=subprocess.STDOUT)
    if proc.returncode:
        print(log.read_text()[-850:]);raise SystemExit(proc.returncode)
    parts=[packet,log,out/(base+'Report-AR.html'),out/(base+'Results.csv')]
    external=out/(base+'SHA256.txt')
    external.write_text(''.join(sha(p)+'  '+p.name+'\n' for p in parts))
    subprocess.run(['sha256sum','-c',external.name],cwd=out,check=True)
    print('Clean verification OK',len(files))
if __name__=='__main__':main()
