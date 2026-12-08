"""Create a portable, hash-verified Capture trial package; exclude QA bitmaps."""
from pathlib import Path
import hashlib
import json
import zipfile
from export_capture_all import OUT, ROOT, checksum, write_json


def main():
    files=sorted(p for p in OUT.rglob('*') if p.is_file() and 'qa' not in p.relative_to(OUT).parts and p.name!='PACKAGE_SHA256.json')
    hashes={p.relative_to(OUT).as_posix():checksum(p) for p in files}
    write_json(OUT/'PACKAGE_SHA256.json',hashes)
    files.append(OUT/'PACKAGE_SHA256.json')
    dest=ROOT/'R2_Capture17_All_001.zip'
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
        for p in files: z.write(p,'R2_CAPTURE_ALL_001/'+p.relative_to(OUT).as_posix())
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        for name,sha in hashes.items():
            assert hashlib.sha256(z.read('R2_CAPTURE_ALL_001/'+name)).hexdigest()==sha
    print('ZIP PASS',dest.name,'files',len(files),'bytes',dest.stat().st_size)


if __name__=='__main__': main()
