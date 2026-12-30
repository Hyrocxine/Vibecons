#!/usr/bin/env python3
"""Install a private copy of Vibecons and reversibly select a variant."""
from pathlib import Path as P
import os,sys,shutil,subprocess,json,argparse,hashlib
src=P(__file__).resolve().parent
home=P.home()
data=P(os.getenv('XDG_DATA_HOME') or home/'.local/share')
conf=P(os.getenv('XDG_CONFIG_HOME') or home/'.config')
state=data/'vibecons-install'
record=state/'state.json'
css=conf/'gtk-4.0/gtk.css'
interface='org.gnome.desktop.interface'
shell='org.gnome.shell.extensions.user-theme'
targets={data/'icons/Vibecons':src/'Icons/Vibecons',data/'backgrounds/Vibecons':src/'Wallpapers'}
for k in ['Light','Dark']:
 n='Vibecons-'+k;targets[data/'themes'/n]=src/'Themes'/n
def exists(p):return p.exists() or p.is_symlink()
def gs(*args):
 return subprocess.run(['gsettings',*args],check=True,stdout=subprocess.PIPE,text=True).stdout.strip()
def save():
 t=state/'new.json';t.write_text(json.dumps(m,indent=2));t.replace(record)
def digest(p):
 h=hashlib.sha256()
 for f in sorted(p.rglob('*')):
  if f.is_symlink():h.update(str(f.relative_to(p)).encode()+os.readlink(f).encode())
  elif f.is_file() and f.name!='icon-theme.cache':h.update(str(f.relative_to(p)).encode()+f.read_bytes())
 return h.hexdigest()
def version(s):
 import re
 r=re.fullmatch(r'(\d+)\.(\d+)\.(\d+)(?:-(alpha|beta|rc)\.(\d+))?',s)
 if not r:sys.exit('Invalid release version '+s)
 return (*map(int,r.groups()[:3]),['alpha','beta','rc',None].index(r[4]),int(r[5] or 0))
def clean():
 for d in targets:
  item=m['files'][str(d)]
  if d.is_symlink() or not d.is_dir() or digest(d)!=item['digest']:
   print('Local changes or missing folder:',d);return False
 return True
def verify_source():
 for d in targets.values():
  if not d.is_dir():sys.exit('Missing release folder '+str(d)+'. Extract the published release first.')
 for line in (src/'MANIFEST.sha256').read_text().splitlines():
  h,f=line.split('  ',1)
  if not (src/f).is_file() or hashlib.sha256((src/f).read_bytes()).hexdigest()!=h:sys.exit('Damaged or missing file '+f)
def recover():
 if not swap.exists():return
 plan=json.loads(swap.read_text())
 if m.get('generation')!=plan['generation']:
  for i,d in enumerate(targets):
   saved=state/('swap-old'+str(i))
   if saved.exists():
    if d.exists():d.rename(state/('swap-new'+str(i)))
    saved.rename(d)
 else:
  for i in range(len(targets)):
   saved=state/('swap-old'+str(i));back=state/('rollback'+str(i))
   if saved.exists():
    if back.exists():shutil.rmtree(back)
    saved.rename(back)
 for i in range(len(targets)):
  tmp=state/('swap-new'+str(i))
  if tmp.exists():shutil.rmtree(tmp)
 swap.unlink()
def upgrade(rollback=False):
 import uuid,copy
 current=m.get('version','0.0.0')
 if rollback and 'rollback' not in m:sys.exit('No previous installation to restore.')
 target=m['rollback']['version'] if rollback else release
 if not rollback:
  if version(current)>version(target):sys.exit('A newer version is installed. Use rollback from the current package.')
  if current==target:print('Already installed',target);return
  verify_source()
 if not clean():sys.exit('Update stopped. Save local changes and restore the installed files before retrying.')
 nxt=copy.deepcopy(m)
 nxt.update(version=target,generation=uuid.uuid4().hex,rollback=dict(version=current,files=m['files']))
 journal=state/'journal.tmp';journal.write_text(json.dumps({'generation':nxt['generation']}));journal.replace(swap)
 try:
  for i,(dest,source) in enumerate(targets.items()):
   tmp=state/('swap-new'+str(i))
   if rollback:source=state/('rollback'+str(i))
   shutil.copytree(source,tmp)
   h=digest(tmp)
   if rollback and h!=m['rollback']['files'][str(dest)]['digest']:raise ValueError('Changed rollback snapshot')
   nxt['files'][str(dest)]['digest']=h
  for i,dest in enumerate(targets):
   dest.rename(state/('swap-old'+str(i)))
   (state/('swap-new'+str(i))).rename(dest)
  t=state/'next.json';t.write_text(json.dumps(nxt,indent=2));t.replace(record)
 finally:
  m.update(json.loads(record.read_text()));recover()
 print('Installed',target,'from',current)

def install():
 if record.exists():
  if a.action in ("install","upgrade"):upgrade()
  return
 verify_source()
 if exists(state):sys.exit('Existing install state directory. Check '+str(state))
 for p in targets.values():
  if not p.is_dir():sys.exit('Missing '+str(p))
 state.mkdir(parents=True)
 m.update(version=release,settings={},files={},css=None)
 try:
  for i,(dest,start) in enumerate(targets.items()):
   dest.parent.mkdir(parents=True,exist_ok=True)
   if dest.resolve() in src.parents or dest.resolve()==src:raise ValueError('Move the unpacked installer outside the target directory first.')
   tmp=state/('stage'+str(i));shutil.copytree(start,tmp)
   item={'backup':None,'digest':digest(tmp)}
   if exists(dest):
    b=state/('previous'+str(i));dest.rename(b);item['backup']=str(b)
   m['files'][str(dest)]=item
   tmp.rename(dest)
  save()
 except BaseException:
  for name,item in reversed(list(m['files'].items())):
   d=P(name)
   if d.exists():shutil.rmtree(d)
   if item['backup']:P(item['backup']).rename(d)
  shutil.rmtree(state);raise
 print('Installed both Vibecons themes, icons, cursors and wallpapers.')
def setkey(schema,key,value):
 k=schema+' '+key
 old=gs('get',schema,key)
 if k not in m['settings']:m['settings'][k]={'was':old}
 m['settings'][k]['set']=value;save()
 gs('set',schema,key,value)
def override(mode):
 previous=m.get('css')
 if exists(css):
  if not css.is_symlink() or os.readlink(css)!=previous:
   if mode:sys.exit('Existing GTK 4 CSS preserved. No override applied.')
   return
  css.unlink()
 m['css']=None
 if mode:
  css.parent.mkdir(parents=True,exist_ok=True)
  target=data/'themes'/('Vibecons-'+mode)/'gtk-4.0/vibecons.css'
  css.symlink_to(target);m['css']=str(target)
 save()
def remove():
 for k,item in m['settings'].items():
  schema,key=k.split()
  if gs('get',schema,key)==item['set']:gs('set',schema,key,item['was'])
 override(None)
 for name,item in m['files'].items():
  d=P(name)
  if exists(d):
   if not d.is_symlink() and d.is_dir() and digest(d)==item['digest']:shutil.rmtree(d)
   else:
    import uuid
    keep=d.with_name(d.name+'.saved-'+uuid.uuid4().hex[:8]);d.rename(keep);print('Preserved changes in',keep)
  if item['backup']:P(item['backup']).rename(d)
 for i in range(len(targets)):
  path=state/('rollback'+str(i))
  if path.is_dir():shutil.rmtree(path)
 record.unlink()
 if not any(state.iterdir()):state.rmdir()
 print('Vibecons uninstalled.')
ap=argparse.ArgumentParser(description=__doc__)
release=(src/'VERSION').read_text().strip()
version(release)
ap.add_argument('--version',action='version',version=release)
ap.add_argument('action',nargs='?',default='install',choices=['install','light','dark','uninstall','verify','upgrade','rollback','status'])
for cmd in ('upgrade','verify','rollback','status'):
 ap.add_argument('--'+cmd,dest='flag',action='store_const',const=cmd)
ap.add_argument('--gtk4',action='store_true',help='Opt into additional GTK 4 user CSS')
ap.add_argument('--shell',action='store_true',help='Use the enabled User Themes extension')
ap.add_argument('--wallpaper',action='store_true',help='Set both desktop backgrounds')
a=ap.parse_args()
a.action=a.flag or a.action
if os.geteuid()==0:sys.exit('Run as your desktop user without sudo.')
import fcntl
data.mkdir(parents=True,exist_ok=True)
lock=os.open(data,os.O_RDONLY)
fcntl.flock(lock,fcntl.LOCK_EX)
swap=state/'transaction.json'
m=json.loads(record.read_text()) if record.exists() else {}
if m and set(m['files'])!=set(map(str,targets)):sys.exit('Install paths differ. Check XDG_DATA_HOME.')
recover()
if a.action=='status':
 print('Package',release,'Installed',m.get('version','unversioned' if m else 'none'),'Rollback',m.get('rollback',{}).get('version','none'));sys.exit()
if a.action in ['verify','rollback','upgrade'] and not m:sys.exit('No installation found.')
if a.action=='verify':
 verify_source()
 if not clean():sys.exit(1)
 print('Package and installed files verified.');sys.exit()
if a.action=='rollback':upgrade(True);sys.exit()
if a.action=='uninstall':
 if record.exists():remove()
 sys.exit()
install()
if a.action in ('install','upgrade'):sys.exit()
mode=a.action.title();theme='Vibecons-'+mode
if not shutil.which('gsettings'):sys.exit('Installed. Use GNOME Tweaks to select Vibecons.')
for key,val in [('gtk-theme',theme),('icon-theme','Vibecons'),('cursor-theme','Vibecons')]:setkey(interface,key,repr(val))
if 'color-scheme' in gs('list-keys',interface).split():setkey(interface,'color-scheme',repr('prefer-dark' if mode=='Dark' else 'default'))
if a.shell or shell+' name' in m['settings']:
 if shell in gs('list-schemas').split():setkey(shell,'name',repr(theme))
 else:print('Choose '+theme+' manually in the User Themes extension.')
if a.wallpaper:
 bg='org.gnome.desktop.background'
 for key,variant in [('picture-uri','Light'),('picture-uri-dark','Dark')]:
  if key in gs('list-keys',bg).split():setkey(bg,key,repr((data/'backgrounds/Vibecons'/('Vibecons-'+variant+'.svg')).as_uri()))
if a.gtk4 or m.get('css'):override(mode)
print(theme+' selected. Reopen applications to refresh.')
