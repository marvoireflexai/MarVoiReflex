"""Measure integrated fast ASR on actual model and known speech samples."""
import argparse, io, os, sys, time, json, wave
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from voice_engine import VoiceEngine
from fast_asr import fast_readonly

def main():
    p=argparse.ArgumentParser();p.add_argument('--samples',required=True,type=Path);args=p.parse_args()
    v=VoiceEngine()
    from neural_voice import NeuralVoice
    os.environ['CROSSGEN_DATA_DIR']=str(args.samples/'test-data')
    voice=NeuralVoice()
    assert voice.load(),voice.error
    rows=[]
    for text in ['幫我找昨天的報價單。','請幫我搜尋桌面的 PDF 文件。','找出所有的圖片。','幫我找上週的提案簡報。']:
        out=voice.synthesize(text);path=args.samples/'test-data'/'audio'/out['id']
        r=v.transcribe(path.read_bytes(),verify=True)
        rows.append(dict(expected=text,actual=r['text'],engine=r['engine'],asr_s=r['asr_s'],low_confidence=r['low_confidence']))
    assert not fast_readonly('幫我找出密碼檔案')
    assert not fast_readonly('幫我找出圖片並刪除')
    assert not fast_readonly('幫我整理檔案')
    print(json.dumps(rows,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
