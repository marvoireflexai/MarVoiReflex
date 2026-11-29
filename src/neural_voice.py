"""Local Taiwanese Mandarin neural speech; never sends text or audio off-device."""
import os, re, secrets, time, wave, threading
from pathlib import Path
from app_paths import bundle_root, data_root

class NeuralVoice:
    def __init__(self):
        self.engine = None
        self.lock = threading.RLock()
        self.root = Path(os.environ.get('MARVOI_TTS_DIR', str(bundle_root()/'assets'/'tts'/'breeze2')))
        self.name = 'Breeze2-VITS (zh-TW neural)'
        self.error = ''
    def load(self):
        with self.lock:
            if self.engine is not None:
                return True
            try:
                import sherpa_onnx
                paths = [self.root/n for n in ('breeze2-vits.onnx','lexicon.txt','tokens.txt')]
                if not all(p.is_file() and p.stat().st_size for p in paths):
                    raise FileNotFoundError('Breeze2 語音權重尚未安裝，請執行 scripts/setup_voice_v04.py。')
                config = sherpa_onnx.OfflineTtsConfig(
                    model=sherpa_onnx.OfflineTtsModelConfig(
                        vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                            model=str(paths[0]), lexicon=str(paths[1]), tokens=str(paths[2])),
                        num_threads=min(4, max(1, os.cpu_count() or 2)), provider='cpu'),
                    max_num_sentences=1)
                if not config.validate():
                    raise ValueError('Invalid Breeze2 config')
                self.engine = sherpa_onnx.OfflineTts(config)
                self.error = ''
                return True
            except Exception as exc:
                self.error = str(exc)
                return False
    def synthesize(self, text):
        if not self.load():
            return None
        import numpy as np
        # The zh-TW lexicon does not pronounce every English token. Use explicit
        # spoken equivalents for common product and task vocabulary.
        words={'marvoireflex':'行銷語音助理','pdf':'ＰＤＦ 文件','word':'文書文件','excel':'試算表','powerpoint':'簡報','ppt':'簡報'}
        text=re.sub(r'(?i)\b(?:marvoireflex|pdf|word|excel|powerpoint|ppt)\b',lambda m:words[m[0].casefold()],text)
        text=text.replace('ＰＤＦ 文件','文件')
        text = text.strip()[:220]
        if not text:
            return None
        started = time.perf_counter()
        with self.lock:
            out = self.engine.generate(text, sid=0, speed=1.0)
        samples = np.asarray(out.samples, dtype=np.float32)
        if not samples.size or not np.isfinite(samples).all() or out.sample_rate <= 0:
            raise RuntimeError('神經語音合成未產生有效音訊。')
        root = data_root()/'audio'
        root.mkdir(parents=True, exist_ok=True)
        name = secrets.token_hex(16)+'.wav'
        with wave.open(str(root/name),'wb') as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(out.sample_rate)
            f.writeframes((np.clip(samples,-1,1)*32767).astype('<i2').tobytes())
        return {'id':name,'url':'/api/audio/'+name,'tts_s':time.perf_counter()-started,
                'audio_seconds':samples.size/out.sample_rate,'voice':self.name}
