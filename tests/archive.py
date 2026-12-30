from pathlib import Path
import configparser,tarfile,hashlib,io,struct,xml.etree.ElementTree as XML
from PIL import Image
root=Path(__file__).resolve().parents[1]
name='Vibecons-'+(root/'VERSION').read_text().strip()+'.tar.gz'
dist=root/'dist'
assert hashlib.sha256((dist/name).read_bytes()).hexdigest()+'  '+name==(dist/'SHA256SUMS').read_text().strip()
actual={};dirs={};syms=set();cursors=set()
with tarfile.open(dist/name) as z:
 for t in z:
  assert t.isfile() and t.name.startswith('Vibecons/') and '..' not in t.name.split('/')
  p=Path(t.name);k=t.name.split('/',1)[1];b=z.extractfile(t).read()
  if k=='MANIFEST.sha256':expected={l[66:]:l[:64] for l in b.decode().splitlines()};continue
  assert k not in actual
  actual[k]=hashlib.sha256(b).hexdigest()
  if k.startswith('Icons/Vibecons/'):
   if p.suffix=='.png':
    s=int(p.parent.name.split('x')[0]);dirs.setdefault(s,set()).add(p.stem)
    im=Image.open(io.BytesIO(b));im.load();assert im.mode=='RGBA' and im.size==(s,s) and im.getbbox()
   if p.suffix=='.svg':XML.fromstring(b);syms.add(p.stem)
   if p.parent.name=='cursors':
    assert b[:4]==b'Xcur';cursors.add(p.name)
    for i in range(struct.unpack_from('<I',b,12)[0]):
     typ,size,pos=struct.unpack_from('<3I',b,16+i*12)
     h,t2,s2,v,w,y,xh,yh,delay=struct.unpack_from('<9I',b,pos)
     assert h==36 and t2==typ and s2==size==w==y and xh<w and yh<y and pos+h+w*y*4<=len(b)
   if p.name=="coverage.tsv":assert b"monogram" not in b.lower()
   if p.name=='coverage.tsv':inventory={l.split('\t')[0] for l in b.decode().splitlines()[1:]}
assert actual==expected
assert len(dirs)==9 and len(cursors)==112 and len(inventory)>=2480 and {'window-maximize','window-minimize','window-restore','ptyxis','lpf','86Box'} <= inventory
assert all(d==inventory-syms for d in dirs.values())
print('Verified',len(actual),'files,',len(inventory),'lookups and',len(cursors),'cursor names')
