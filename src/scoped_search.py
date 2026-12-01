"""Independent broad and selected-folder indexes, with only one active scanner."""
from pathlib import Path
import json,os
from local_files import LocalFiles

class ScopeStore:
    def __init__(self,root,options,presentation=False):
        self.root=Path(root)
        self.marker=self.root/'active-search-scope.json'
        self.broad=LocalFiles(root,autoload=False,**options)
        folder_options=dict(options)
        folder_options['excluded']=tuple(options.get('excluded',()))+(self.root,)
        self.folder=LocalFiles(self.root/'selected-folder',autoload=False,**folder_options)
        self.active=self.broad
        try:selected=json.loads(self.marker.read_text(encoding='utf-8')).get('active')
        except (OSError,ValueError,AttributeError):selected=None
        if selected=='folder':
            # Never silently fall back to a private broad scope if a folder disappears.
            self.active=self.folder
            self.folder.restore()
        else:self.broad.restore()
        if presentation and selected is None and not self.broad.mode:self.broad.set_scope('personal')
    def _save(self):
        tmp=self.marker.with_suffix('.tmp')
        tmp.write_text(json.dumps({'active':'folder' if self.active is self.folder else 'broad'}),encoding='utf-8')
        os.replace(tmp,self.marker)
    def switch(self,mode,folder=None):
        if mode=='folder':
            selected=self.folder.validate_folder(folder)
            target=self.folder
        elif mode in ('personal','drives'):target=self.broad
        elif mode is None:
            self.active.pause()
            self.broad.set_scope(None);self.folder.set_scope(None)
            self.active=self.broad;self._save();return self.active
        else:raise ValueError('無效搜尋範圍。')
        previous=self.active
        # Scope workers cannot continue reading after the epoch changes.
        previous.pause()
        try:
            try:saved=json.loads(target.settings.read_text(encoding='utf-8'))
            except (OSError,ValueError):saved=None
            target.set_scope(mode,resume=saved,folder=selected if mode=='folder' else None)
        except Exception:
            # Never widen scope after an invalid folder selection.
            previous.pause()
            previous.restore()
            raise
        self.active=target;self._save()
        return target
    def close(self):
        self.broad.close();self.folder.close()
