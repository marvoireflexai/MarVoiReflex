"""Frozen Windows entrypoint for the restricted search-only preview."""
import os,sys,traceback
from pathlib import Path

def run():
    if '--atomic-move' in sys.argv:raise SystemExit('The search preview is read-only.')
    os.environ['MARVOI_SEARCH_ONLY']='1'
    os.environ.setdefault('CROSSGEN_DATA_DIR',str(Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'MVR-Search-Preview'))
    if '--search-only' not in sys.argv:sys.argv.append('--search-only')
    try:
        from main import main
        main()
    except Exception:
        traceback.print_exc()
        raise SystemExit(1)

if __name__=='__main__':run()
