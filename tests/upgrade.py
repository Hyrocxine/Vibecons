"""Small, isolated installer regression test. Never changes real settings."""
from pathlib import Path
import tempfile,os,shutil,hashlib,subprocess,json
repo=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as work:
 base=Path(work);root=base/'package';data=base/'data'
 env=dict(os.environ,HOME=work,XDG_DATA_HOME=str(data),XDG_CONFIG_HOME=str(base/'config'))
 root.mkdir()
 for n in ('install.sh','manage.py','uninstall.sh'):shutil.copy(repo/n,root/n)
 def build(v):
  (root/'VERSION').write_text(v)
  for name in ['Icons/Vibecons','Themes/Vibecons-Light','Themes/Vibecons-Dark','Wallpapers']:
   f=root/name/'file';f.parent.mkdir(parents=True,exist_ok=True);f.write_text(v)
  (root/'MANIFEST.sha256').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f.relative_to(root))+'\n' for f in root.rglob('file')))
 def run(*args,fail=False):
  p=subprocess.run([root/'install.sh',*args],env=env,capture_output=True,text=True)
  print(p.stdout,p.stderr)
  assert (p.returncode!=0)==fail
 icon=data/'icons/Vibecons/file';icon.parent.mkdir(parents=True);icon.write_text('original')
 build('0.8.0');run();run('--verify')
 record=data/'vibecons-install/state.json'
 m=json.loads(record.read_text());m.pop('version');record.write_text(json.dumps(m))
 build('0.9.0-beta.1');run('--upgrade');run('upgrade');run('status')
 assert icon.read_text()=='0.9.0-beta.1'
 run('rollback');assert icon.read_text()=='0.8.0'
 run('upgrade');run('verify')
 build('0.9.0-beta.2');icon.write_text('local');run('upgrade',fail=True);assert icon.read_text()=='local'
 icon.write_text('0.9.0-beta.1');run('upgrade');assert icon.read_text()=='0.9.0-beta.2'
 build('0.9.0-beta.1');run('upgrade',fail=True)
 build('0.9.0');(root/'Wallpapers/file').write_text('corrupt');run('upgrade',fail=True)
 assert icon.read_text()=='0.9.0-beta.2'
 run('uninstall');assert icon.read_text()=='original'
 print('PASS')
