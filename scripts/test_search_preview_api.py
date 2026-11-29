"""Run the actual Windows app and its authenticated HTTP endpoints in isolation."""
import sys,os,time,subprocess,json,hashlib,tempfile
from pathlib import Path
import requests
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from neural_voice import NeuralVoice

def main():
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument("--exe",type=Path);args=ap.parse_args()
    # Presentation mode generates a unique session; only its fixture files are indexed.
    home=Path.home()/'MVR-Presentation';home.mkdir(exist_ok=True)
    prior={p.name for p in home.glob('session-*')}
    env=dict(os.environ,PYTHONUTF8='1',MARVOI_ASSETS_ROOT=str(ROOT),MARVOI_SEARCH_ONLY='1')
    with tempfile.TemporaryDirectory() as tmp:
        log=Path(tmp)/'app.log'
        with log.open('wb') as stream:
            cmd=[str(args.exe.resolve()),'--presentation','--no-browser'] if args.exe else [sys.executable,str(ROOT/'src/main.py'),'--search-only','--presentation','--no-browser']
            proc=subprocess.Popen(cmd,env=env,stdout=stream,stderr=stream)
        try:
            state=None;deadline=time.monotonic()+25;start=time.monotonic()
            while time.monotonic()<deadline:
                if proc.poll() is not None:raise RuntimeError(log.read_text(encoding='utf-8',errors='replace'))
                paths=[p/'state'/'connection.json' for p in home.glob('session-*') if p.name not in prior]
                for p in paths:
                    try:state=json.loads(p.read_text(encoding='utf-8'))
                    except (OSError,ValueError):continue
                    data=p.parent;break
                if state:break
                time.sleep(.05)
            assert state,'no connection record'
            origin=state['origin'];headers={'X-MarVoi-Key':state['token'],'Origin':origin}
            def get(path):
                r=requests.get(origin+path,headers=headers,timeout=10);r.raise_for_status();return r.json()
            def post(path,v=None,raw=None,extra=None,timeout=30):
                h=dict(headers,**(extra or {}));r=requests.post(origin+path,headers=h,json=v,data=raw,timeout=timeout);assert r.ok, (r.status_code,r.text[:800]);return r
            while time.monotonic()<deadline:
                status=get('/api/status')
                if status['error']:raise RuntimeError(status['error'])
                if status['ready'] and get('/api/local/status')['state']=='complete':break
                time.sleep(.05)
            assert status['ready'] and status['search_only']
            startup=time.monotonic()-start
            assert requests.get(origin+'/api/status',timeout=3).status_code==403
            assert requests.get(state['url'],timeout=5).status_code==200
            result=post('/api/text',{'mode':'chat','text':'幫我找昨天下載的 PDF'}).json()['result']
            assert result['status']=='searched',result
            assert result['selected']==['春季活動_提案.pdf'],result
            f=result['file_results'][0]
            downloaded=post('/api/results/file',{'source':'local','id':f['id'],'action':'download'}).content
            source=data.parent/'DemoFiles'/'Downloads'/'春季活動_提案.pdf'
            assert downloaded==source.read_bytes()
            result=post('/api/text',{'mode':'task','text':'找內容包含「Synthetic campaign proposal」的 PDF'}).json()['result']
            assert result['selected']==['春季活動_提案.pdf'],result
            denied=requests.post(origin+'/api/assets/demo',headers=headers,json={},timeout=5)
            assert denied.status_code==403
            # Exercise full ASR -> task -> result cards -> actual neural audio pipeline.
            os.environ['CROSSGEN_DATA_DIR']=tmp
            os.environ['MARVOI_TTS_DIR']=str(ROOT/'assets/tts/breeze2')
            tts=NeuralVoice();assert tts.load(),tts.error
            audio=tts.synthesize('幫我找春季活動的文案。')
            raw=(Path(tmp)/'audio'/audio['id']).read_bytes()
            call=post('/api/call/start',{}).json()
            assert call['tts_ready'],call
            out=post('/api/voice/turn',raw=raw,extra={'Content-Type':'audio/wav','X-Voice-Mode':'task','X-Call-ID':call['call_id']}).json()
            assert out['status']=='ok',out
            assert out['result']['selected']==['春季活動_社群文案.txt'],out
            assert out['audio'],out
            assert requests.get(origin+out['audio']['url'],headers=headers,timeout=5).content[:4]==b'RIFF'
            print(json.dumps({'startup_s':startup,'mode':'frozen search-only presentation' if args.exe else 'source search-only presentation','text_search':True,'content_search':True,'byte_identical_download':True,'mutation_denied':True,'voice_recognized':out['recognized'],'voice_engine':out['asr'],'voice_result':out['result']['selected'],'voice_metrics':out['metrics'],'neural_audio':True,'real_microphone':False},ensure_ascii=False,indent=2))
            post('/api/shutdown',{})
            proc.wait(timeout=15)
        finally:
            if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
if __name__=='__main__':main()
