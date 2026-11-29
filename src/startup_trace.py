"""Opt-in headless test startup diagnostics. Never logs tokens, file paths or speech."""
import faulthandler,os,time
_log=None

def enable():
    global _log
    if _log is not None:return
    path=os.environ.get('MARVOI_BOOT_TRACE')
    if not path:return
    try:
        _log=open(path,'a',encoding='utf-8',buffering=1)
        faulthandler.enable(file=_log,all_threads=True)
        faulthandler.dump_traceback_later(35,repeat=True,file=_log)
        mark('entry')
    except (OSError,RuntimeError,ValueError):pass

def mark(stage):
    if _log:
        try:_log.write(f'{time.monotonic():.3f} {stage}\n');_log.flush()
        except OSError:pass

def ready():
    mark('http-ready')
    if _log:faulthandler.cancel_dump_traceback_later()
