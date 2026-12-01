from pathlib import Path
from packaging.requirements import Requirement
from packaging.markers import default_environment
from packaging.utils import parse_wheel_filename,canonicalize_name
from packaging.tags import mac_platforms,cpython_tags,compatible_tags
import json,zipfile,email,subprocess,sys,requests,hashlib,tarfile,io,struct
ROOT=Path(__file__).resolve().parents[1]
kit=ROOT/'dist/arm64-kit'
wheels=kit/'wheelhouse'
env=default_environment();env.update(os_name='posix',sys_platform='darwin',platform_system='Darwin',platform_machine='arm64',platform_release='23.0.0',platform_version='Darwin Kernel Version 23.0.0',python_version='3.12',python_full_version='3.12.16',implementation_name='cpython',implementation_version='3.12.16',platform_python_implementation='CPython',extra='')
plats=list(mac_platforms((14,0),'arm64'))
tags=set(cpython_tags((3,12),abis=['cp312'],platforms=plats))|set(compatible_tags((3,12),interpreter='cp312',platforms=plats))
def load_wheels():
 rows={}
 for f in sorted(wheels.glob('*.whl')):
  name,version,_,wtags=parse_wheel_filename(f.name)
  with zipfile.ZipFile(f) as z:
   assert not z.testzip(),f.name
   meta=email.message_from_bytes(z.read(next(n for n in z.namelist() if n.endswith('.dist-info/METADATA'))))
  assert wtags&tags,f.name
  rows[canonicalize_name(name)]=(f,version,meta)
 return rows
for attempt in range(3):
 rows=load_wheels();missing={}
 for name,(f,v,m) in rows.items():
  for req in m.get_all('Requires-Dist',[]):
   r=Requirement(req)
   if r.marker and not r.marker.evaluate(env):continue
   key=canonicalize_name(r.name)
   if key not in rows:missing[key]=str(r)
   elif rows[key][1] not in r.specifier:raise RuntimeError(f'{name} needs {r}; found {rows[key][1]}')
 if not missing:break
 print('Target-specific dependencies:',missing,flush=True)
 # Fix cross-host marker resolution; target-only hf-xet pinned to the proven ARM64 CI version.
 wanted=['hf-xet==1.8.0' if k=='hf-xet' else v for k,v in missing.items()]
 subprocess.run([sys.executable,'-m','pip','download','--disable-pip-version-check','--only-binary=:all:','--no-deps','--platform','macosx_14_0_arm64','--implementation','cp','--python-version','3.12','--abi','cp312','-d',str(wheels),*wanted],check=True)
else:raise RuntimeError('Incomplete dependency closure')
# Remove irrelevant host-specific wheels (pip cross-target resolves some Windows markers).
for name in ('colorama','pyreadline3'):
 if name in rows:rows.pop(name)[0].unlink()
rows=load_wheels()
# Ensure no target-required dependency has been lost.
for name,(f,v,m) in rows.items():
 for raw in m.get_all('Requires-Dist',[]):
  r=Requirement(raw)
  if r.marker and not r.marker.evaluate(env):continue
  assert canonicalize_name(r.name) in rows and rows[canonicalize_name(r.name)][1] in r.specifier,(name,raw)
manifest=[]
from concurrent.futures import ThreadPoolExecutor
def verified(item):
 name,(f,v,m)=item
 digest=hashlib.sha256(f.read_bytes()).hexdigest()
 j=requests.get(f'https://pypi.org/pypi/{name}/{v}/json',timeout=25);j.raise_for_status()
 source=next(x for x in j.json()['urls'] if x['filename']==f.name)
 assert source['digests']['sha256']==digest,f.name
 return {'name':name,'version':str(v),'file':f.name,'sha256':digest,'size':f.stat().st_size,'upstream':source['url']}
with ThreadPoolExecutor(max_workers=8) as pool:manifest=list(pool.map(verified,rows.items()))
(kit/'requirements.lock').write_text('\n'.join(f"{x['name']}=={x['version']} --hash=sha256:{x['sha256']}" for x in manifest)+'\n',encoding='ascii',newline='\n')
(kit/'wheel-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print('Verified macOS 14 arm64 wheel dependency closure:',len(manifest),sum(x['size'] for x in manifest),flush=True)
url='https://github.com/astral-sh/python-build-standalone/releases/download/20261110/cpython-3.12.16%2B20261110-aarch64-apple-darwin-install_only.tar.gz'
runtime=kit/'python-arm64.tar.gz'
expected='e956e60bc9465d577ef8062059aa05cd3a2665b4b8678a2ed24e432368330b8f'
if not runtime.is_file() or hashlib.sha256(runtime.read_bytes()).hexdigest()!=expected:
 with requests.get(url,stream=True,timeout=120) as r:
  r.raise_for_status()
  with runtime.open('wb') as f:
   for chunk in r.iter_content(1024*1024):f.write(chunk)
assert hashlib.sha256(runtime.read_bytes()).hexdigest()==expected
with tarfile.open(runtime,'r:gz') as t:
 names=t.getnames()
 assert 'python/bin/python3.12' in names and any(n.startswith('python/lib/python3.12/ensurepip') for n in names)
 # Trusted upstream archive; check member names remain under python.
 assert all(n.startswith('python/') or n=='python' for n in names)
 print('Upstream CPython runtime hash verified:',runtime.stat().st_size,flush=True)
