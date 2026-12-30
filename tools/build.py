"""Build the installable beta from the checked-in masters. No network needed."""
from pathlib import Path as P
import io,tarfile,json,hashlib,sys,gzip
from PIL import Image
src=P(__file__).resolve().parents[1]
version=(src/'VERSION').read_text().strip()
out=src/'dist';out.mkdir(exist_ok=True)
name='Vibecons-'+version+'.tar.gz'
assets=src/'assets'
icons=json.loads((assets/'icons.json').read_text())
manifest=[]
with (out/name).open('wb') as stream,gzip.GzipFile(filename='',fileobj=stream,mode='wb',mtime=0,compresslevel=3) as gz,tarfile.open(fileobj=gz,mode='w|') as z:
 def add(path,data):
  item=tarfile.TarInfo('Vibecons/'+path);item.mode=0o755 if path.endswith('.sh') else 0o644;item.size=len(data)
  z.addfile(item,io.BytesIO(data))
  manifest.append(hashlib.sha256(data).hexdigest()+'  '+path)
 for folder in ('Themes','Wallpapers','Previews'):
  for f in sorted((src/folder).rglob('*')):
   if f.is_file() and not f.name.startswith('.'):add(str(f.relative_to(src)),f.read_bytes())
 for f in 'LICENSE NOTICE.md README.md CHANGELOG.md VERSION install.sh uninstall.sh manage.py'.split():add(f,(src/f).read_bytes())
 prefix='Icons/Vibecons/'
 for f in sorted(assets.rglob('*')):
  if f.is_file() and f.parent.name!='masters' and not f.name.startswith('.'):add(prefix+str(f.relative_to(assets)),f.read_bytes())
 for n in ('LICENSE','NOTICE.md'):add(prefix+n,(src/n).read_bytes())
 for s in (16,22,24,32,48,64,96,128,256):
  cache={}
  for n,k in icons.items():
   if k not in cache:
    data=(assets/'masters'/(k+'.png')).read_bytes()
    assert hashlib.sha256(data).hexdigest()[:24]==k
    if s!=256:
     buf=io.BytesIO();Image.open(io.BytesIO(data)).resize((s,s),Image.Resampling.LANCZOS).save(buf,'PNG');data=buf.getvalue()
    cache[k]=data
   add(prefix+f'{s}x{s}/{n}.png',cache[k])
 add('MANIFEST.sha256',('\n'.join(manifest)+'\n').encode())
(out/'SHA256SUMS').write_text(hashlib.sha256((out/name).read_bytes()).hexdigest()+'  '+name+'\n')
print(name,len(manifest))
