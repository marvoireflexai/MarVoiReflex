"""Isolated end-to-end image index UI and API acceptance. Does NOT record a microphone."""
from pathlib import Path
import argparse, json, os, sys, subprocess, tempfile, time, random, requests
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--exe',type=Path);p.add_argument('--browser',action='store_true');args=p.parse_args()
    home=Path.home()/'MVR-Presentation';home.mkdir(exist_ok=True);before=set(home.glob('session-*'))
    env=dict(os.environ,PYTHONUTF8='1',MARVOI_ASSETS_ROOT=str(ROOT),MARVOI_SEARCH_ONLY='1')
    with tempfile.TemporaryDirectory() as tmp:
        with (Path(tmp)/'app.log').open('wb') as log:
            cmd=[str(args.exe.resolve()),'--presentation','--no-browser'] if args.exe else [sys.executable,str(ROOT/'src/main.py'),'--search-only','--presentation','--no-browser']
            proc=subprocess.Popen(cmd,env=env,stdout=log,stderr=log)
        state=None
        try:
            deadline=time.monotonic()+30
            while time.monotonic()<deadline:
                for sess in set(home.glob('session-*'))-before:
                    try:state=json.loads((sess/'state/connection.json').read_text(encoding='utf-8'));break
                    except (OSError,ValueError):continue
                if state:break
                if proc.poll() is not None:raise RuntimeError('app exited')
                time.sleep(.1)
            assert state
            origin=state['origin'];headers={'X-MarVoi-Key':state['token'],'Origin':origin}
            def get(path):
                r=requests.get(origin+path,headers=headers,timeout=15);assert r.ok,r.text;return r.json()
            def post(path,v=None,raw=None):
                r=requests.post(origin+path,headers=headers,json=v,data=raw,timeout=60);assert r.ok,(r.status_code,r.text[:600]);return r
            while time.monotonic()<deadline:
                status=get('/api/status')
                if status['error']:raise RuntimeError(status['error'])
                if status['ready'] and get('/api/local/status')['state']=='complete':break
                time.sleep(.1)
            assert status['ready'],status
            font=ImageFont.truetype(os.environ.get('MVR_TEST_FONT','C:/Windows/Fonts/msjh.ttc'),62)
            pics=sess/'DemoFiles/Pictures'
            im=Image.new('RGB',(1000,350),'white');d=ImageDraw.Draw(im)
            d.text((45,60),'春季優惠 品牌行銷',font=font,fill='black');im.save(pics/'opaque_ocr.png')
            ref=Image.new('RGB',(420,300),'white');d=ImageDraw.Draw(ref);rng=random.Random(20261130)
            d.rectangle((8,8,411,291),outline='#1b3153',width=6)
            for i in range(26):
                x=rng.randint(25,370);y=rng.randint(25,170);r=rng.randint(5,21)
                d.ellipse((x,y,x+r*2,y+r*2),outline='#162741',width=3);d.line((x,y,x+r,y+r*2),fill='#ba2039',width=2)
            d.text((30,196),'MVR 9427',font=font,fill='#162741')
            refpath=Path(tmp)/'reference.png';ref.save(refpath)
            poster=Image.new('RGB',(1300,1000),'#dde7ed');d=ImageDraw.Draw(poster);d.text((60,80),'LAYOUT 2026',font=font,fill='#253341')
            poster.paste(ref.resize((315,225),Image.Resampling.LANCZOS),(770,630));poster.save(pics/'opaque_logo.png')
            decoy=Image.new('RGB',(1000,800),'white');d=ImageDraw.Draw(decoy);d.text((200,300),'MVR 2026',font=font,fill='black');decoy.save(pics/'opaque_decoy.png')
            post('/api/local/refresh',{})
            assert requests.post(origin+'/api/local/image-index',headers=headers,json={'consent':False},timeout=10).status_code==403
            assert requests.post(origin+'/api/local/image-index',json={'consent':True},timeout=10).status_code==403
            if args.browser:
                from playwright.sync_api import sync_playwright,expect
                pw=sync_playwright().start();browser=pw.chromium.launch(channel='msedge' if sys.platform=='win32' else None,headless=True)
                page=browser.new_page(viewport={'width':1280,'height':900});errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
                page.goto(state['url'],wait_until='domcontentloaded');page.locator('#taskTab').click()
                expect(page.locator('#imageIndexEnable')).to_be_visible(timeout=15000)
                page.locator('#imageIndexEnable').click()
            else:post('/api/local/image-index',{'consent':True})
            t=time.perf_counter();deadline=time.monotonic()+120
            while time.monotonic()<deadline:
                v=get('/api/local/status')['image_index']
                if v['state']=='complete' and v['total']==6:break
                if v['state']=='error':raise RuntimeError(v)
                time.sleep(.2)
            assert v['indexed']==6 and v['ocr']==6 and v['logo']==6 and v['errors']==0,v
            report={'mode':'frozen' if args.exe else 'source','index':v,'index_seconds':time.perf_counter()-t,'unauthorized_index_denied':True}
            def task(q):return post('/api/text',{'mode':'task','text':q}).json()['result']
            r=task('找出文字包含「春季優惠」的圖片');assert r['selected']==['opaque_ocr.png'],r
            report['ocr']=r['selected']
            r=post('/api/local/logo',raw=refpath.read_bytes()).json()['result'];assert r['selected']==['opaque_logo.png'],r
            report['logo']=r['selected']
            result=r['file_results'][0];raw=post('/api/results/file',{'source':'local','id':result['id'],'action':'download'}).content
            assert raw==(pics/'opaque_logo.png').read_bytes()
            report['original_bytes_verified']=True
            if args.browser:
                page.locator('#taskInput').fill('找出文字包含「春季優惠」的圖片');page.locator('#taskSend').click()
                expect(page.locator('#files')).to_contain_text('opaque_ocr.png',timeout=15000)
                expect(page.locator('#logoReference')).to_be_enabled(timeout=15000)
                page.locator('#logoReferenceFile').set_input_files(str(refpath))
                expect(page.locator('#files')).to_contain_text('opaque_logo.png',timeout=15000)
                page.locator('#callTab').click();expect(page.locator('#micTestStart')).to_be_visible(timeout=15000)
                page.locator('#micTestStart').click();expect(page.locator('#micTestPrompt')).to_contain_text('1/5')
                page.locator('#micTestNext').click()
                with page.expect_download() as dl:page.locator('#micTestExport').click()
                exported=json.loads(Path(dl.value.path()).read_text(encoding='utf-8'))
                assert exported['successes']==0 and exported['results'][0]['pass'] is False and not exported['completed']
                assert not errors,errors
                report['browser']={'ocr_search':True,'reference_upload':True,'mic_acceptance_ui':True,'skipped_case_counted_as_failure':True,'page_errors':errors}
                # Close browser after explicit shutdown to avoid detach timing conflict.
            post('/api/local/scope',{'mode':None,'consent':False})
            assert not get('/api/local/status')['image_index']['enabled']
            denied=requests.post(origin+'/api/results/file',headers=headers,json={'source':'local','id':result['id'],'action':'download'},timeout=10)
            assert denied.status_code==403
            report['revoke_result_denied']=True;report['real_microphone_tested']=False
            print('REPORT',json.dumps(report,ensure_ascii=False),flush=True)
            if args.browser:browser.close();pw.stop()
        finally:
            if state and proc.poll() is None:
                try:requests.post(state['origin']+'/api/shutdown',headers={'X-MarVoi-Key':state['token'],'Origin':state['origin']},json={},timeout=4)
                except Exception:pass
            if proc.poll() is None:
                try:proc.wait(timeout=15)
                except subprocess.TimeoutExpired:proc.terminate();proc.wait()
if __name__=='__main__':main()
