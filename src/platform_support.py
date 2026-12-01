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


def choose_folder():
    """Native, explicitly initiated picker; the returned path still needs scope consent."""
    if MAC:
        script='POSIX path of (choose folder with prompt "選擇 MarVoiReflex 要搜尋的資料夾")'
        cmd=['/usr/bin/osascript','-e',script]
    elif os.name=='nt':
        script='[Console]::OutputEncoding=[Text.UTF8Encoding]::new(); Add-Type -AssemblyName System.Windows.Forms; $d=New-Object System.Windows.Forms.FolderBrowserDialog; $d.Description="Select one folder for MarVoiReflex"; $d.ShowNewFolderButton=$false; try { if($d.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK){[Console]::WriteLine($d.SelectedPath)} } finally {$d.Dispose()}'
        cmd=['powershell.exe','-NoProfile','-STA','-Command',script]
    else:raise RuntimeError('不支援原生資料夾選擇器。可手動輸入絕對路徑。')
    try:r=subprocess.run(cmd,capture_output=True,timeout=180)
    except subprocess.TimeoutExpired:raise ValueError('資料夾選擇逾時。')
    if r.returncode:
        if MAC and b'-128' in r.stderr:return None
        raise RuntimeError('無法開啟系統資料夾選擇器，請手動輸入路徑。')
    return r.stdout.decode('utf-8',errors='strict').strip() or None
