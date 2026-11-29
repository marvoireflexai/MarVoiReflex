"""Local SenseVoice INT8 recognizer. Never uses a network service."""
import os, re, threading
from pathlib import Path
from app_paths import bundle_root
from local_files import wants_search, blocked_request, workspace_request

def fast_readonly(text):
    # Only explicit, non-mutating file searches may bypass precise ASR.
    # Result cards are previews; file opening remains a user action.
    text=text.strip()
    if text.rstrip('。！？') in ('繼續搜尋','繼續搜尋下一批','搜尋下一批','下一批'):return True
    return bool(wants_search(text) and re.match(r'^(?:(?:請|麻煩|可以|能不能|可不可以|幫我|幫忙|先)\s*)*(?:找出|找一下|找找|找|搜尋|搜索|尋找|列出|查找|查詢)',text)
                and not blocked_request(text) and not workspace_request(text)
                and not re.search(r'不要|不用|不必|別|怎麼|如何|為什麼|教我|什麼意思',text))

class FastASR:
    name='SenseVoice Small INT8'
    def __init__(self):
        self.root=Path(os.environ.get('MARVOI_SENSEVOICE_DIR',str(bundle_root()/'assets'/'asr'/'sensevoice-small')))
        self.engine=None
        self.lock=threading.RLock()
        self.error=''
    def load(self):
        with self.lock:
            if self.engine is not None:return True
            try:
                import sherpa_onnx
                model=self.root/'model.int8.onnx';tokens=self.root/'tokens.txt'
                if not model.is_file() or not tokens.is_file():return False
                self.engine=sherpa_onnx.OfflineRecognizer.from_sense_voice(
                    model=str(model),tokens=str(tokens),language='auto',use_itn=True,
                    num_threads=min(4,max(1,os.cpu_count() or 2)),provider='cpu')
                return True
            except Exception as e:
                self.error=str(e);return False
    def decode(self,audio):
        if not self.load():return ''
        with self.lock:
            stream=self.engine.create_stream()
            stream.accept_waveform(16000,audio)
            self.engine.decode_stream(stream)
            return re.sub(r'<\|[^|]*\|>','',stream.result.text).strip()
