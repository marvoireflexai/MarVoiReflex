from pathlib import Path
import io,json,os,re,secrets,threading,time,wave,sys
from performance import cpu_threads
from neural_voice import NeuralVoice
from fast_asr import FastASR,fast_readonly
from app_paths import bundle_root,data_root
from speech_pipeline import MoonshineAdapter,normalized,speech_present

class VoiceEngine:
    def __init__(self):self.model=None;self.lock=threading.RLock();self.load_s=0;self.voice_name=None;self.moonshine=MoonshineAdapter();self.moonshine_ready=False;self.asr_name="faster-whisper-small int8 CPU";self.initialized=False;self.neural=NeuralVoice();self.fast=FastASR();self.fast_ready=False
    def ensure(self):
        with self.lock:
            if self.initialized:return
            from opencc import OpenCC
            started=time.perf_counter();self.converter=OpenCC('s2twp')
            self.fast_ready=self.fast.load()
            self.moonshine_ready=self.moonshine.load()
            if self.fast_ready:self.asr_name=self.fast.name+' / Whisper fallback'
            elif self.moonshine_ready:self.asr_name='moonshine-zh-tiny-streaming + whisper fallback'
            else:self.ensure_whisper()
            self.load_s=time.perf_counter()-started
            if self.neural.load():self.voice_name=self.neural.name
            elif os.name=='nt' and os.environ.get('MARVOI_ALLOW_SAPI')=='1':
                try:self.voices()
                except Exception:self.voice_name=None
            else:self.voice_name=None
            self.initialized=True
    def ensure_whisper(self):
        if self.model:return
        from faster_whisper import WhisperModel
        base=bundle_root()/'assets'/'asr'
        explicit=os.environ.get('MARVOI_ASR_DIR')
        candidates=[Path(explicit)] if explicit else [base/'faster-whisper-large-v3-turbo',base/'faster-whisper-medium',base/'faster-whisper-small']
        model=next((p for p in candidates if (p/'model.bin').is_file()),None)
        if model is None:raise FileNotFoundError('沒有可用的本機語音辨識權重。')
        self.model=WhisperModel(str(model),device='cpu',compute_type='int8',cpu_threads=cpu_threads(),num_workers=1,local_files_only=True)
        self.asr_name=(self.fast.name+' / ' if self.fast_ready else '')+model.name+' int8 CPU'
    def reset_stream(self):self.moonshine.reset()
    def close(self):self.moonshine.close();self.moonshine_ready=False;self.initialized=False
    def partial(self,content,key):
        if not self.moonshine_ready:return None
        from faster_whisper.audio import decode_audio
        audio=decode_audio(io.BytesIO(content),sampling_rate=16000)
        if not 0<len(audio)<=64000:raise ValueError('Partial audio limit exceeded')
        import numpy as np
        if not np.isfinite(audio).all():raise ValueError('Invalid audio')
        text=self.moonshine.partial(key,audio)
        return self.converter.convert(text) if text else text
    @staticmethod
    def split(text):
        clean=re.sub(r'[^\S\n]+',' ',re.sub(r'[\x60#*_]+','',text)).strip()[:220]
        return [piece[i:i+70] for piece in re.split(r'(?<=[。！？!?；;])\s*|\n+',clean) if piece for i in range(0,len(piece),70)]
    def voices(self):
        import pythoncom,win32com.client
        pythoncom.CoInitialize();speaker=None;token=None
        try:
            speaker=win32com.client.Dispatch('SAPI.SpVoice');items=[]
            for token in speaker.GetVoices():
                lang=token.GetAttribute('Language').lower();name=token.GetDescription()
                if any(x in lang.split(';') for x in ['404','804','c04']):items.append(name)
            if not items:raise RuntimeError('這台 Windows 尚未安裝離線中文朗讀語音。')
            self.voice_name=next((x for x in items if 'Hanhan' in x),items[0]);return items
        finally:
            token=None;speaker=None;pythoncom.CoUninitialize()
    def transcribe(self,content,verify=False,force_precise=False):
        self.ensure()
        import numpy as np
        from faster_whisper.audio import decode_audio
        start=time.perf_counter();audio=decode_audio(io.BytesIO(content),sampling_rate=16000)
        if not 0.15<=len(audio)/16000<=22:raise ValueError('每次語音需介於 0.15 到 22 秒。')
        if not np.isfinite(audio).all():raise ValueError('無效音訊。')
        rms=float(np.sqrt(np.mean(audio**2)));base={'audio_seconds':len(audio)/16000,'rms':rms}
        def result(text,engine,low=False,alternative=None):
            return dict(base,text=text,engine=engine,low_confidence=low,alternative=alternative,asr_s=time.perf_counter()-start)
        peak=float(np.max(np.abs(audio)))
        if rms<.00015 or peak<.0008:return result('','silence')
        # Endpoint detection already trims silence. Avoid a second hard VAD veto.
        if peak>0:audio=np.clip(audio*min(12.0,0.8/peak),-1,1)
        primary=''
        if self.fast_ready and not force_precise:
            try:
                if not speech_present(audio):return result('','silero-vad')
                primary=self.converter.convert(self.fast.decode(audio)).strip()
                if fast_readonly(primary):return result(primary,'sensevoice-readonly')
                # The restricted preview can offer clarification without a full Whisper model.
                if os.environ.get('MARVOI_SEARCH_ONLY')=='1' and primary:
                    return result(primary,'sensevoice-preview',True)
            except Exception:primary=''
        if self.moonshine_ready and not primary:
            try:primary=self.converter.convert(self.moonshine.final(audio) or '').strip()
            except Exception:primary=''
        # Moonshine is an optional partial transcript aid; final transcript uses Whisper.
        try:
            with self.lock:
                self.ensure_whisper()
                opts=dict(language='zh',beam_size=2,temperature=0,condition_on_previous_text=False,vad_filter=False,without_timestamps=True,max_new_tokens=160)
                segments,info=self.model.transcribe(audio,**opts)
                parts=list(segments)
                if not parts or all(x.avg_logprob < -1.0 for x in parts):
                    opts.update(beam_size=5,vad_filter=True,vad_parameters={'min_silence_duration_ms':350,'speech_pad_ms':300})
                    retry,_=self.model.transcribe(audio,**opts)
                    retry=list(retry)
                    if retry and (not parts or sum(x.avg_logprob for x in retry)/len(retry)>sum(x.avg_logprob for x in parts)/len(parts)):
                        parts=retry
            text=self.converter.convert(''.join(x.text for x in parts).strip())
            low=not parts or sum(x.avg_logprob for x in parts)/max(1,len(parts))<-1.0
            if parts and all(x.no_speech_prob>.85 and x.avg_logprob<-1 for x in parts):text=''
            return result(text,'whisper',low,primary if primary and normalized(primary)!=normalized(text) else None)
        except Exception:
            if primary:return result(primary,'unverified',True)
            raise
    def synthesize(self,text):
        text=re.sub(r'[`#*_]+','',text).strip()
        if not text:return None
        neural=self.neural.synthesize(text)
        if neural:
            self.trim_cache(data_root()/'audio')
            return neural
        if os.name!='nt' or os.environ.get('MARVOI_ALLOW_SAPI')!='1':return None
        import pythoncom,win32com.client
        if not text:return None
        text=text[:220];root=data_root()/'audio';root.mkdir(parents=True,exist_ok=True);name=secrets.token_hex(16)+'.wav';target=root/name;start=time.perf_counter();pythoncom.CoInitialize()
        stream=None;speaker=None;token=None;tokens=[]
        try:
            speaker=win32com.client.Dispatch('SAPI.SpVoice')
            tokens=list(speaker.GetVoices());token=next((t for t in tokens if t.GetDescription()==self.voice_name),None)
            if token is None:
                token=next((t for t in tokens if '404' in t.GetAttribute('Language').lower().split(';')),None)
            if token is None:raise RuntimeError('找不到離線中文朗讀語音。')
            self.voice_name=token.GetDescription();speaker.Voice=token;speaker.Rate=1;speaker.Volume=100
            stream=win32com.client.Dispatch('SAPI.SpFileStream');stream.Open(str(target),3,False);speaker.AudioOutputStream=stream
            speaker.Speak(text,16);stream.Close();stream=None
        finally:
            if stream:
                try:stream.Close()
                except Exception:pass
            stream=None;speaker=None;token=None;tokens=[];pythoncom.CoUninitialize()
        with wave.open(str(target),'rb') as f:seconds=f.getnframes()/f.getframerate()
        self.trim_cache(root)
        return {'id':name,'url':'/api/audio/'+name,'tts_s':time.perf_counter()-start,'audio_seconds':seconds,'voice':self.voice_name}
    @staticmethod
    def trim_cache(root):
        files=sorted((p for p in root.glob('*.wav') if re.fullmatch(r'[0-9a-f]{32}\.wav',p.name)),key=lambda p:p.stat().st_mtime,reverse=True);total=0
        for i,p in enumerate(files):
            total+=p.stat().st_size
            if i>30 or total>64*1024**2:
                if p.resolve().parent==root.resolve():p.unlink(missing_ok=True)
