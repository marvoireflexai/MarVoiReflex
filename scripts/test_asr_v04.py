"""Measure actual local ASR on known synthetic audio at normal and low volume.
Not a physical microphone test and not a real-user accuracy estimate.
"""
from pathlib import Path
import sys,os,json,io,wave,time,re
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from voice_engine import VoiceEngine
from opencc import OpenCC

def cer(expected,observed):
    def norm(s):return re.sub(r'[\W_]+','',OpenCC('s2twp').convert(s)).casefold()
    a,b=norm(expected),norm(observed)
    d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        nxt=[i]
        for j,y in enumerate(b,1):nxt.append(min(nxt[-1]+1,d[j]+1,d[j-1]+(x!=y)))
        d=nxt
    return d[-1]/max(1,len(a))

def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--model-dir',required=True)
    p.add_argument('--samples',required=True,type=Path)
    args=p.parse_args()
    os.environ['MARVOI_ASR_DIR']=str(Path(args.model_dir).resolve())
    v=VoiceEngine()
    # ASR test isolates recognition from TTS installation.
    v.ensure()
    results=[]
    for i,expected in [(2,'我找到三份報價單，你可以直接開啟原始文件。'),(3,'請稍等一下，我正在搜尋圖片。')]:
        data=(args.samples/f'sample-{i}.wav').read_bytes()
        for gain in [1,.10]:
            with wave.open(io.BytesIO(data),'rb') as src:
                x=np.frombuffer(src.readframes(src.getnframes()),dtype='<i2').astype(np.float32)
                params=src.getparams()
            buf=io.BytesIO()
            with wave.open(buf,'wb') as w:
                w.setparams(params);w.writeframes((x*gain).astype('<i2').tobytes())
            out=v.transcribe(buf.getvalue(),verify=True)
            results.append({'expected':expected,'gain':gain,'actual':out['text'],'low_confidence':out['low_confidence'],'cer':cer(expected,out['text']),'asr_s':out['asr_s']})
    print(json.dumps({'model':v.asr_name,'synthetic_audio_only':True,'results':results},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
