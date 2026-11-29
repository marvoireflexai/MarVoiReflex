"""Run real local neural inference; no SAPI, no simulated samples."""
import os, sys, tempfile, wave
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from neural_voice import NeuralVoice
def main():
    import argparse, json, shutil
    p=argparse.ArgumentParser()
    p.add_argument('--model-dir',required=True)
    p.add_argument('--out',required=True,type=Path)
    args=p.parse_args()
    os.environ['MARVOI_TTS_DIR']=args.model_dir
    with tempfile.TemporaryDirectory() as d:
        os.environ['CROSSGEN_DATA_DIR']=d
        engine=NeuralVoice()
        assert engine.load(),engine.error
        results=[]
        args.out.mkdir(parents=True,exist_ok=True)
        for i,text in enumerate(['你好，我是 MarVoiReflex。今天想找什麼檔案？','我找到三份報價單，你可以直接開啟原始文件。','請稍等一下，我正在搜尋圖片。']):
            out=engine.synthesize(text)
            assert out and out['voice']==engine.name
            file=Path(d)/'audio'/out['id']
            with wave.open(str(file),'rb') as f:
                assert f.getnframes()>0 and f.getnchannels()==1
                assert f.getframerate()>8000
            shutil.copyfile(file,args.out/f'sample-{i+1}.wav')
            results.append({'text':text,'voice':out['voice'],'seconds':out['audio_seconds'],'synthesis_s':out['tts_s']})
        print(json.dumps(results,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
