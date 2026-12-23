"""Run checksum-pinned arithmetic evidence only on an isolated runner."""
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys
import time
from urllib.request import urlopen
import zipfile

BASE = 'https://raw.githubusercontent.com/konoha-ily2/packing-optimality-certificates/1c3d4544589bf6c8c9359e1cd482285a3972b1f7/paper/evidence/'
HASHES = {5:'834ddb73fdaf301105907c27b21095b038325c73d8a59012f18a14f93f917ed3',
          6:'26ec83434f792ec527cf00b5e8fc716a74e289bdfc49a0d665729cde0d007a84',
          7:'eb3a98b3abeea65da9f2e4a0db806429dafb1c8e42f1fbc3da71865c93d6eaa4'}
INNER = {5:('pyramid_replay.zip','0075fc03a1859bbcb77f0af7b55592e1136629f65349165fc274b4b99b0f46b8'),
         7:('P7_equality_evidence.zip','034673cf9edc8a05810df9a730a6a73a1370d2653ad27863545de7ef325223a0')}


def extract(data, root):
    root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if sum(i.file_size for i in archive.infolist()) > 128*1024*1024:
            raise ValueError('Archive too large')
        for item in archive.infolist():
            path = PurePosixPath(item.filename)
            if path.is_absolute() or '..' in path.parts or stat.S_ISLNK(item.external_attr >> 16):
                raise ValueError('Unsafe archive member')
            if item.is_dir(): continue
            target = root / str(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(item))


def main():
    work, output = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    output.mkdir(parents=True, exist_ok=True)
    records = []
    for n in (5,6,7):
        data = urlopen(BASE+f'p{n}-editorial-v1.7.1.zip',timeout=60).read(16*1024*1024)
        if hashlib.sha256(data).hexdigest() != HASHES[n]:
            raise ValueError('Changed evidence package')
        outer = work / f'p{n}'
        extract(data, outer)
        if n in INNER:
            filename, expected = INNER[n]
            data = (outer/filename).read_bytes()
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError('Changed nested evidence')
            extract(data, outer/'replay')
            roots = list((outer/'replay').rglob('replay.py'))
            if len(roots) != 1: raise ValueError('Ambiguous replay')
            root = roots[0].parent
            cases = ['--manifest-only','central','upper'] if n == 5 else ['--manifest-only','equality']
        else:
            root, cases = outer, ['--manifest-only','all']
        for case in cases:
            start = time.monotonic()
            arguments = [] if case == 'all' else [case]
            run = subprocess.run([sys.executable,'-I','-B',str(root/'replay.py'),*arguments],
                                 cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=3600,
                                 env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1'})
            text = run.stdout.decode('utf8',errors='replace')
            (output/f'p{n}-{case.lstrip("-")}.txt').write_text(text,encoding='utf8')
            record = {'paper':n,'case':case,'exit_code':run.returncode,
                      'seconds':round(time.monotonic()-start,3),'archive_sha256':HASHES[n]}
            records.append(record)
            (output/'summary.json').write_text(json.dumps(records,indent=2),encoding='utf8')
            print(json.dumps(record),flush=True)
            print(text[-12000:],flush=True)
    if any(r['exit_code'] for r in records): raise SystemExit(1)


if __name__ == '__main__': main()
