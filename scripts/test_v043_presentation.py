"""v0.4.3 regression: scope isolation, preserved broad index, both text inputs, large results."""
import argparse,json,os,sys,subprocess,tempfile,time,sqlite3
from contextlib import closing
from pathlib import Path
import requests
from macos_test_boot import launch_env,await_connection,shutdown_test_process
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))

def unit_scope():
    from scoped_search import ScopeStore
    from local_files import LocalFiles
    with tempfile.TemporaryDirectory(dir=Path.home(),prefix='mvr-scope-regression-') as temp:
        base=Path(temp);broad=base/'broad';folder=broad/'demo';other=broad/'personal-fixture'
        folder.mkdir(parents=True);other.mkdir()
        (folder/'展示檔案.txt').write_text('demo',encoding='utf-8');(other/'私人檔案.txt').write_text('synthetic private fixture',encoding='utf-8')
        options=dict(discover=lambda mode:[(broad,'documents')],max_entries=None,max_seconds=None)
        root=base/'state';root.mkdir()
        store=ScopeStore(root,options)
        def wait(local):
            t=time.monotonic()+8
            while local.state=='scanning' and time.monotonic()<t:time.sleep(.03)
            assert local.state=='complete',local.status()
        try:
            local=store.switch('personal');wait(local)
            assert local.count==2
            with local._db() as db:
                db.execute('CREATE TABLE image_settings(key TEXT PRIMARY KEY,value TEXT NOT NULL)')
                db.execute("INSERT INTO image_settings VALUES('consent','yes')")
            hit=local.search('找檔名包含私人檔案')['local_results'][0]
            limited=store.switch('folder',str(folder));wait(limited)
            assert limited.count==1 and limited.db!=local.db
            assert not limited.search('找檔名包含私人檔案')['selected']
            assert limited.search('找檔名包含展示檔案')['selected']==['展示檔案.txt']
            try:limited._result_path(hit['id']);raise AssertionError('Old broad handle was accepted')
            except PermissionError:pass
            with local._db() as db:assert db.execute("SELECT value FROM image_settings WHERE key='consent'").fetchone()==('yes',)
            store.close()
            store=ScopeStore(root,options)
            assert store.active is store.folder
            wait(store.active);assert store.active.count==1 and store.broad.worker is None
            restored=store.switch('personal');wait(restored);assert restored.count==2
            with restored._db() as db:assert db.execute("SELECT value FROM image_settings WHERE key='consent'").fetchone()==('yes',)
            store.switch(None);assert not store.broad.db.exists() and not store.folder.db.exists()
        finally:store.close()
    return {'persistent_folder_selection':True,'broad_index_preserved':True,'old_handle_rejected':True,'inactive_broad_scanner_not_started':True,'revocation_clears_both':True}

def run(args):
    unit=unit_scope()
    env=dict(os.environ,PYTHONUTF8='1',MARVOI_ASSETS_ROOT=str(ROOT),MARVOI_SEARCH_ONLY='1')
    with tempfile.TemporaryDirectory() as tmp:
        env,sess,extra=launch_env(env,tmp)
        with (Path(tmp)/'app.log').open('wb') as log:
            cmd=[str(args.exe.resolve()),'--presentation','--no-browser'] if args.exe else [sys.executable,str(ROOT/'src/main.py'),'--search-only','--presentation','--no-browser']
            proc=subprocess.Popen(cmd+extra,env=env,stdout=log,stderr=log)
        state=None
        try:
            state=await_connection(proc,sess,tmp)
            origin=state['origin'];headers={'X-MarVoi-Key':state['token'],'Origin':origin}
            def req(path,body=None,code=200):
                r=requests.get(origin+path,headers=headers,timeout=20) if body is None else requests.post(origin+path,headers=headers,json=body,timeout=60)
                assert r.status_code==code,(r.status_code,r.text[:500])
                return r
            def status():return req('/api/local/status').json()
            def wait_scope(mode,n=None):
                until=time.monotonic()+45
                while time.monotonic()<until:
                    s=status()
                    if s['mode']==mode and s['state']=='complete' and (n is None or s['indexed']==n):return s
                    time.sleep(.1)
                raise AssertionError(s)
            def wait_image(n):
                until=time.monotonic()+100
                while time.monotonic()<until:
                    s=status()['image_index']
                    if s and s['state']=='complete' and s['indexed']==n and not s['errors']:return s
                    time.sleep(.2)
                raise AssertionError(s)
            until=time.monotonic()+60
            while time.monotonic()<until:
                if req('/api/status').json()['ready']:break
                time.sleep(.15)
            broad=wait_scope('personal')
            pics=sess/'DemoFiles/Pictures';docs=sess/'DemoFiles/Documents'
            req('/api/local/image-index',{'consent':True})
            wait_image(3)
            def task(q):return req('/api/text',{'mode':'task','text':q}).json()['result']
            original=task('找檔名包含IMG_4128')['file_results'][0]
            req('/api/local/scope',{'mode':'folder','folder':str(pics),'consent':False},403)
            req('/api/local/scope',{'mode':'folder','folder':str(sess),'consent':True},403)
            assert status()['mode']=='personal'
            if args.browser:
                from playwright.sync_api import sync_playwright,expect
                pw=sync_playwright().start();browser=pw.chromium.launch(channel='msedge' if sys.platform=='win32' else None,headless=True)
                page=browser.new_page(viewport={'width':1280,'height':720});errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
                page.goto(state['url'],wait_until='domcontentloaded');page.locator('#taskTab').click()
                expect(page.locator('#taskInput')).to_be_visible()
                page.locator('#localFolder').click();page.locator('#folderPath').fill(str(pics));page.locator('#folderApply').click()
                expect(page.locator('#folderDialog')).not_to_be_visible(timeout=15000)
            else:req('/api/local/scope',{'mode':'folder','folder':str(pics),'consent':True})
            s=wait_scope('folder',3);assert len(s['roots'])==1 and Path(s['roots'][0]['path'])==pics
            req('/api/results/file',{'source':'local','id':original['id'],'action':'download'},403)
            assert not task('找出所有 PDF')['selected']
            req('/api/local/image-index',{'consent':True});wait_image(3)
            r=task('幫我找汽車的照片');assert r['selected']==['IMG_4128.jpg'],r
            assert all(Path(a['path']).is_relative_to(pics) for a in r['file_results'])
            a=r['file_results'][0];assert req('/api/results/file',{'source':'local','id':a['id'],'action':'download'}).content==(pics/'IMG_4128.jpg').read_bytes()
            # The broad index still contains its original image-consent and content rows.
            with closing(sqlite3.connect(sess/'state/local-search/files.sqlite3')) as db:
                assert db.execute("SELECT value FROM image_settings WHERE key='consent'").fetchone()==('yes',)
                assert db.execute('SELECT count(*) FROM image_content').fetchone()[0]==3
            ui={}
            if args.browser:
                for w,h in [(1280,720),(1024,640),(800,600)]:
                    page.set_viewport_size({'width':w,'height':h})
                    box=page.locator('#taskInput').bounding_box();assert box and box['width']>=100 and box['y']+box['height']<=h,box
                page.set_viewport_size({'width':1280,'height':720})
                page.locator('#taskInput').fill('幫我找汽車的照片');page.locator('#taskSend').click()
                expect(page.locator('#files')).to_contain_text('IMG_4128.jpg',timeout=15000)
                box=page.locator('#files .result-thumb').first.bounding_box();assert box['width']>=105,box
                expect(page.locator('#files')).to_have_class('files grid-results')
                page.locator('#resultLayout').click();expect(page.locator('#files')).to_have_class('files')
                page.locator('#resultLayout').click();expect(page.locator('#files')).to_have_class('files grid-results')
                page.locator('#files .result-thumb').first.click()
                expect(page.locator('#resultPreviewDialog')).to_be_visible()
                box=page.locator('#resultPreviewDialog').bounding_box();assert box['width']>=.85*1280 and box['height']>=.85*720,box
                ui['preview_px']=[box['width'],box['height']]
                page.locator('#resultPreviewClose').click()
                page.locator('#callTab').click();page.locator('#callQuickTask').click()
                expect(page.locator('#callTaskInput')).to_be_visible()
                page.locator('#callTaskInput').fill('幫我找汽車的照片');page.locator('#callTaskSend').click()
                expect(page.locator('#callFiles')).to_contain_text('IMG_4128.jpg',timeout=15000)
                box=page.locator('#callTaskInput').bounding_box();assert box and box['y']+box['height']<=720,box
                assert not errors,errors
                ui.update(task_dock_three_viewports=True,call_text_task=True,grid_toggle=True,thumbnail_click=True,js_errors=errors)
                # Many results: ensure a real scrollable file canvas, not a tiny nested slit.
                for i in range(18):(pics/f'展示素材_{i:02}.jpg').write_bytes((pics/'IMG_4128.jpg').read_bytes())
                req('/api/local/refresh',{});wait_scope('folder',21)
                page.locator('#taskTab').click()
                page.locator('#taskInput').fill('找檔名包含展示素材');page.locator('#taskSend').click()
                expect(page.locator('#files .result-file-card')).to_have_count(18,timeout=15000)
                dimensions=[]
                for w,h in [(1440,900),(1280,720),(1024,640),(800,600),(640,480)]:
                    page.set_viewport_size({'width':w,'height':h})
                    page.locator('#files').evaluate('(e)=>{e.scrollTop=0}')
                    box=page.locator('#files').bounding_box();dock=page.locator('#taskInput').bounding_box()
                    assert box['height']>=max(105,h*.35),(w,h,box)
                    assert dock['y']+dock['height']<=h,(w,h,dock)
                    page.locator('#files').evaluate('(e)=>{e.scrollTop=e.scrollHeight}')
                    assert page.locator('#files').evaluate('(e)=>e.scrollTop>0')
                    dimensions.append({'viewport':[w,h],'result_px':[round(box['width']),round(box['height'])]})
                page.set_viewport_size({'width':1280,'height':720})
                before=page.locator('#files').bounding_box()['height']
                page.locator('#resultFocus').click()
                after=page.locator('#files').bounding_box()['height']
                assert after>before and page.locator('#taskInput').is_visible(),(before,after)
                page.locator('#resultFocus').click()
                page.locator('#callTab').click()
                page.locator('#callQuickTask').click()
                page.locator('#callTaskInput').fill('找檔名包含展示素材');page.locator('#callTaskSend').click()
                expect(page.locator('#callFiles .result-file-card')).to_have_count(18,timeout=15000)
                cb=page.locator('#callFiles').bounding_box()
                assert cb['height']>=220,cb
                assert not errors,errors
                ui.update(many_results=18,visible_result_dimensions=dimensions,focus_height_px=round(after),call_result_height_px=round(cb['height']))
            req('/api/local/scope',{'mode':'personal','consent':True});wait_scope('personal',broad['indexed']+(18 if args.browser else 0));wait_image(21 if args.browser else 3)
            assert task('找出所有 PDF')['selected']==['春季活動_提案.pdf']
            req('/api/local/scope',{'mode':None,'consent':False})
            assert not (sess/'state/local-search/files.sqlite3').exists() and not (sess/'state/selected-folder/local-search/files.sqlite3').exists()
            print('REPORT '+json.dumps({'mode':'frozen' if args.exe else 'source','unit':unit,'scoped_images':3,'outside_pdf_excluded':True,'old_broad_result_rejected':True,'broad_image_index_reused':True,'original_bytes_verified':True,'consent_required':True,'outside_presentation_rejected':True,'ui':ui,'real_mac14_tested':False,'native_picker_manually_tested':False},ensure_ascii=False),flush=True)
            if args.browser:browser.close();pw.stop()
        finally:shutdown_test_process(proc,state)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--exe',type=Path);p.add_argument('--browser',action='store_true');run(p.parse_args())
