"""Deterministic, isolated native launch harness for acceptance scripts."""
from pathlib import Path
import os,time,json,uuid,sys
import psutil

def launch_env(env,tmp):
    ident=uuid.uuid4().hex
    home=Path.home()/'MVR-Presentation'
    home.mkdir(exist_ok=True)
    session=home/('session-'+ident)
    assert not session.exists()
    env=dict(env,MARVOI_BOOT_TRACE=str(Path(tmp)/'boot-trace.log'))
    return env,session,['--presentation-session-id',ident]

def await_connection(proc,session,tmp,timeout=100):
    start=time.monotonic()
    file=session/'state'/'connection.json'
    while time.monotonic()-start<timeout:
        if proc.poll() is not None:break
        try:
            state=json.loads(file.read_text(encoding='utf-8'))
            # Windows venv launchers may spawn the interpreter as a child.
            owned={proc.pid}
            if state.get('pid') not in owned:
                try:owned.update(p.pid for p in psutil.Process(proc.pid).children(recursive=True))
                except psutil.Error:pass
            if state.get('pid') in owned and state.get('origin','').startswith('http://127.0.0.1:') and state.get('token'):
                return state
        except (OSError,ValueError):pass
        time.sleep(.1)
    print('LAUNCH FAILED', 'exit=',proc.poll(),'session_created=',session.exists(), 'connection_exists=',file.exists(),flush=True)
    for name in ('app.log','boot-trace.log'):
        path=Path(tmp)/name
        if path.is_file():print(name,path.read_text(encoding='utf-8',errors='replace')[-16000:],flush=True)
    err=session/'state'/'logs'/'startup-error.txt'
    if err.is_file():print('startup-error:',err.read_text(encoding='utf-8',errors='replace')[-16000:],flush=True)
    raise RuntimeError('Native app did not publish an authenticated connection record.')
