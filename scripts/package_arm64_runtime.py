"""Create source + prebuilt native Python fallback; do not claim macOS execution."""
from pathlib import Path
import hashlib,io,json,struct,subprocess,tarfile,zipfile,posixpath,re
from packaging.utils import parse_wheel_filename
from packaging.tags import mac_platforms,cpython_tags,compatible_tags
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'dist/arm64-kit';OUT=ROOT/'dist/search-preview'
SOURCE='867117896e90cb0590965ad9c5bcd56d193d6c7e'
ARCH=0x0100000c
TARGET=(14,0,0)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def version(v):return (v>>16,(v>>8)&255,v&255)
def inspect_slice(raw,offset):
 magic=raw[offset:offset+4]
 endian={b'\xcf\xfa\xed\xfe':'<',b'\xce\xfa\xed\xfe':'<',b'\xfe\xed\xfa\xcf':'>',b'\xfe\xed\xfa\xce':'>'}.get(magic)
 if not endian:raise ValueError('invalid Mach-O slice')
 h=struct.unpack_from(endian+'7I',raw,offset+4) if magic in (b'\xcf\xfa\xed\xfe',b'\xfe\xed\xfa\xcf') else struct.unpack_from(endian+'6I',raw,offset+4)
 cpu,filetype,n=h[0],h[2],h[3]
 pos=offset+(32 if len(h)==7 else 28);versions=[];platforms=[]
 if n>4096:raise ValueError('bad command count')
 for _ in range(n):
  cmd,size=struct.unpack_from(endian+'II',raw,pos)
  if size<8 or pos+size>len(raw):raise ValueError('bad command size')
  if cmd==0x32:
   platform,minos=struct.unpack_from(endian+'II',raw,pos+8);platforms.append(platform);versions.append(version(minos))
  elif cmd==0x24:platforms.append(1);versions.append(version(struct.unpack_from(endian+'I',raw,pos+8)[0]))
  pos+=size
 return cpu,filetype,versions,platforms
def audit(name,raw,rows):
 magic=raw[:4]
 fat={b'\xca\xfe\xba\xbe',b'\xbe\xba\xfe\xca',b'\xca\xfe\xba\xbf',b'\xbf\xba\xfe\xca'}
 thin={b'\xcf\xfa\xed\xfe',b'\xce\xfa\xed\xfe',b'\xfe\xed\xfa\xcf',b'\xfe\xed\xfa\xce'}
 if magic not in fat|thin:return
 if magic in fat:
  endian='>' if magic[0]==0xca else '<';wide=magic in {b'\xca\xfe\xba\xbf',b'\xbf\xba\xfe\xca'}
  n=struct.unpack_from(endian+'I',raw,4)[0]
  # CAFEBABE also starts Java classes; only examine actual native package binaries.
  if n<1 or n>32:
   if name.endswith(('.so','.dylib')):raise ValueError(name)
   return
  offsets=[struct.unpack_from(endian+('Q' if wide else 'I'),raw,8+i*(32 if wide else 20)+8)[0] for i in range(n)]
 else:offsets=[0]
 slices=[inspect_slice(raw,i) for i in offsets]
 native=[x for x in slices if x[0]==ARCH]
 assert native,(name,'no ARM64 slice')
 for cpu,filetype,mins,platforms in native:
  if filetype==1:continue
  assert mins and all(p==1 for p in platforms),(name,'missing macOS minimum')
  assert max(mins)<=TARGET,(name,max(mins))
  rows.append({'file':name,'minimum':'.'.join(map(str,max(mins)))})
def read_safe_tar(path):
 rows=[]
 with tarfile.open(path,'r:gz') as t:
  for member in t:
   assert member.name=='python' or member.name.startswith('python/'),member.name
   assert not member.name.startswith('/') and '..' not in member.name.split('/'),member.name
   if member.issym() or member.islnk():
    dest=posixpath.normpath(posixpath.join(posixpath.dirname(member.name),member.linkname) if member.issym() else member.linkname)
    assert dest.startswith('python/') or dest=='python',(member.name,member.linkname,dest)
   assert not member.isdev(),member.name
   if member.isfile() and member.size>=32:
    f=t.extractfile(member);magic=f.read(4)
    if magic in {b'\xcf\xfa\xed\xfe',b'\xce\xfa\xed\xfe',b'\xfe\xed\xfa\xcf',b'\xfe\xed\xfa\xce',b'\xca\xfe\xba\xbe',b'\xbe\xba\xfe\xca',b'\xca\xfe\xba\xbf',b'\xbf\xba\xfe\xca'}:
     audit('CPython:'+member.name,magic+f.read(),rows)
 return rows
rows=read_safe_tar(BASE/'python-arm64.tar.gz')
assert rows,'Missing CPython native audit'
runtime_count=len(rows)
for f in sorted((BASE/'wheelhouse').glob('*.whl')):
 with zipfile.ZipFile(f) as z:
  for entry in z.infolist():
   assert not entry.filename.startswith('/') and '..' not in entry.filename.split('/'),entry.filename
   if entry.is_dir() or entry.file_size<32:continue
   with z.open(entry) as s:
    magic=s.read(4)
    if magic in {b'\xcf\xfa\xed\xfe',b'\xce\xfa\xed\xfe',b'\xfe\xed\xfa\xcf',b'\xfe\xed\xfa\xce',b'\xca\xfe\xba\xbe',b'\xbe\xba\xfe\xca',b'\xca\xfe\xba\xbf',b'\xbf\xba\xfe\xca'}:
     audit(f.name+':'+entry.filename,magic+s.read(),rows)
print('ARM64 Mach-O audit',len(rows),'slices; max',max(r['minimum'] for r in rows),flush=True)
files={}
archive=subprocess.check_output(['git','archive','--format=zip',SOURCE,'src','web','LICENSE','THIRD_PARTY_NOTICES.md','scripts/download_macos_preview_models.sh'],cwd=ROOT)
with zipfile.ZipFile(io.BytesIO(archive)) as z:
 for n in z.namelist():
  if n.endswith('/'):continue
  if n=='scripts/download_macos_preview_models.sh':files['download_macos_preview_models.sh']=z.read(n).replace(b'\r\n',b'\n')
  else:files[n]=z.read(n)
assert b"APP_VERSION='0.4.3'" in files['src/main.py']
assert all(n in files for n in ('src/search_preview_entry.py','web/voice/index.html','web/voice/live.js'))
assert not any(n.endswith('.gguf') or n.startswith('assets/') or '__pycache__' in n for n in files)
for name in ['MarVoiReflex-ARM64-Start.command','MarVoiReflex-ARM64-Microphone.command']:
 raw=(ROOT/'scripts'/name).read_bytes().replace(b'\r\n',b'\n')
 assert b'\r' not in raw;files[name]=raw
files['README.md']=(ROOT/'docs/arm64-runtime-preview.md').read_bytes()
files['requirements.lock']=(BASE/'requirements.lock').read_bytes()
files['wheel-manifest.json']=(BASE/'wheel-manifest.json').read_bytes()
files['python-arm64.tar.gz']=(BASE/'python-arm64.tar.gz').read_bytes()
assert sha(files['python-arm64.tar.gz'])=='e956e60bc9465d577ef8062059aa05cd3a2665b4b8678a2ed24e432368330b8f'
manifest=json.loads(files['wheel-manifest.json'])
assert len(manifest)==36
for entry in manifest:
 n='wheelhouse/'+entry['file'];raw=(BASE/n).read_bytes()
 assert sha(raw)==entry['sha256'];files[n]=raw
evidence={'release':'0.4.3','type':'source plus native CPython runtime fallback; not frozen app','source_commit':SOURCE,'python':'3.12.16','python_release':'20261110','architecture':'arm64','minimum_target':'14.0','wheel_count':len(manifest),'dependency_closure_target_checked':True,'pypi_sha256_verified':True,'runtime_sha256_verified':True,'native_macho_arm64_slices':len(rows),'cpython_slices':runtime_count,'maximum_declared_minimum':max((r['minimum'] for r in rows),key=lambda x:tuple(map(int,x.split('.')))),'macho_audit':rows,'macos_physical_execution_tested':False,'native_frozen_app_built':False,'model_weights_bundled':False,'notes':'Actual execution requires Apple Silicon Mac. Static audit is not an OS runtime guarantee.'}
files['build-evidence.json']=(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n').encode()
files['PACKAGE-SHA256.txt']=(''.join(sha(raw)+'  '+n+'\n' for n,raw in sorted(files.items()))).encode('ascii')
OUT.mkdir(parents=True,exist_ok=True)
name='MarVoiReflex-v0.4.3-macOS-ARM64-Runtime-Preview.zip';out=OUT/name
prefix='MarVoiReflex-v0.4.3-ARM64-Runtime-Preview/'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
 for n,raw in sorted(files.items()):
  i=zipfile.ZipInfo(prefix+n);i.create_system=3
  i.external_attr=(0o100755 if n.endswith(('.command','.sh')) else 0o100644)<<16
  i.compress_type=zipfile.ZIP_STORED if n.endswith(('.whl','.tar.gz')) else zipfile.ZIP_DEFLATED
  z.writestr(i,raw)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for n,raw in files.items():assert sha(z.read(prefix+n))==sha(raw)
 assert z.getinfo(prefix+'MarVoiReflex-ARM64-Start.command').external_attr>>16==0o100755
digest=hashlib.sha256(out.read_bytes()).hexdigest()
(OUT/'SHA256SUMS-ARM64-Runtime.txt').write_text(digest+'  '+name+'\n',encoding='ascii',newline='\n')
(OUT/'validation-arm64-runtime.json').write_text(json.dumps({k:v for k,v in evidence.items() if k!='macho_audit'}|{'archive_bytes':out.stat().st_size,'archive_sha256':digest,'zip_integrity_verified':True},indent=2)+'\n',encoding='utf-8')
print(json.dumps({'archive':name,'size':out.stat().st_size,'sha256':digest,'arm64_slices':len(rows),'max_minimum':evidence['maximum_declared_minimum']},indent=2),flush=True)
