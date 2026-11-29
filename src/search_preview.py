"""Restricted mode that works without loading a chat or vision LLM."""
class SearchOnlyServices:
    def stop(self):pass

class SearchOnlyWorkspace:
    pending=None
    def catalog(self):return []
    def cancel(self,*args):return {'status':'cancelled','mode':'task','text':'沒有待確認操作。'}

class SearchOnlyAssistant:
    def __init__(self):self.task=SearchOnlyWorkspace()
    def handle(self,*args,**kwargs):
        return {'status':'refused','mode':'task','text':'快速搜尋預覽僅支援唯讀搜尋，不提供素材搬移。'}
