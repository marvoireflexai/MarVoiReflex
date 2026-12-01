"""Frozen Windows/macOS entrypoint for the restricted search-only preview."""
import os,sys,traceback
from pathlib import Path

def run():
    if '--diagnose' in sys.argv:
        from preview_diagnostics import run as diagnose
        raise SystemExit(diagnose())
    if '--no-browser' in sys.argv:
        from startup_trace import enable,mark
        enable();mark('before-main-import')
    if '--atomic-move' in sys.argv:raise SystemExit('The search preview is read-only.')
    os.environ['MARVOI_SEARCH_ONLY']='1'
    if sys.platform=='darwin':
        os.umask(0o077)
        default=Path.home()/'Library/Application Support/MarVoiReflex/SearchPreview'
    else:default=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'MVR-Search-Preview'
    os.environ.setdefault('CROSSGEN_DATA_DIR',str(default))
    if '--search-only' not in sys.argv:sys.argv.append('--search-only')
    try:
        from main import main
        from startup_trace import mark
        mark('main-imported');main()
    except Exception:
        from startup_trace import mark
        mark('entry-exception');traceback.print_exc()
        raise SystemExit(1)

if __name__=='__main__':run()
