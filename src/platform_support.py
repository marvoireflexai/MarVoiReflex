"""OS boundary shared by the Windows and macOS search previews."""
import os,sys,stat,subprocess
from pathlib import Path

MAC=sys.platform=='darwin'

def open_target(target,reveal=False):
    target=Path(target)
    if not target.is_absolute():raise ValueError('Expected an absolute authorized file path.')
    if MAC:
        subprocess.run(['/usr/bin/open',*(['-R'] if reveal else []),str(target)],check=True,timeout=15)
    elif os.name=='nt':
        os.startfile(str(target.parent if reveal else target),'open')
    else:raise RuntimeError('Unsupported operating system')

def open_browser(url):
    if MAC:subprocess.run(['/usr/bin/open',url],check=True,timeout=15)
    elif os.name=='nt':os.startfile(url)
    else:raise RuntimeError('Unsupported operating system')

def lock_instance(f):
    f.seek(0)
    if os.name=='nt':
        import msvcrt
        msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
    else:
        import fcntl
        fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)

def verify_mac_handle(f,path,check):
    if not MAC:return
    import fcntl
    raw=fcntl.fcntl(f.fileno(),50,b'\0'*1024)
    actual=Path(os.fsdecode(raw.split(b'\0',1)[0]))
    if not actual.is_absolute() or actual.resolve()!=Path(path).resolve():
        raise PermissionError('實際檔案位置已變更。')
    check(actual)

def write_json(path,value):
    import json
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
