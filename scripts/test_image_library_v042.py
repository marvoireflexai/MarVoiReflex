"""Real model + persistent SQLite, independent scoped fixtures. No personal files scanned."""
from pathlib import Path
import sys,tempfile,io,time,random,os,json,hashlib
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from local_files import LocalFiles
from fast_vision import FastVision
from image_library import ImageLibrary
from image_features import ImageFeatures
from result_files import ResultFiles
from presentation import create_session

def wait_index(lib,timeout=160):
    stop=time.monotonic()+timeout
    while time.monotonic()<stop:
        s=lib.status()
        if s['state']=='complete' and s['total']>0:
            assert s['indexed']==s['total'] and not s['errors'],s
            return s
        if s['state']=='error':raise RuntimeError(s)
        time.sleep(.15)
    raise RuntimeError(lib.status())

def run():
    report={}
    with tempfile.TemporaryDirectory(dir=Path.home(),prefix='mvr-image-library-') as tmp:
        root=Path(tmp);docs=root/'authorized';docs.mkdir()
        state,fixture=create_session(root/'fixture')
        pics=fixture/'Pictures'
        car=(pics/'IMG_4128.jpg').read_bytes()
        bottle=(pics/'IMG_0631.jpg').read_bytes()
        for i in range(64):(docs/f'opaque_{i:03}.jpg').write_bytes(bottle)
        old=docs/'opaque_old.jpg';old.write_bytes(car)
        os.utime(old,(time.time()-86400*3,)*2)
        font=ImageFont.truetype(os.environ.get('MVR_TEST_FONT','C:/Windows/Fonts/msjh.ttc'),62)
        im=Image.new('RGB',(1000,350),'white');d=ImageDraw.Draw(im)
        d.text((45,60),'春季優惠 品牌行銷',font=font,fill='black');d.text((45,170),'MVR LAB 2026',font=font,fill='black')
        im.save(docs/'opaque_text.png')
        # Original reference and independent layout with same local mark, plus visually different decoy.
        ref=Image.new('RGB',(420,300),'white');d=ImageDraw.Draw(ref);rng=random.Random(20261130)
        d.rectangle((8,8,411,291),outline='#1b3153',width=6)
        for i in range(26):
            x=rng.randint(25,370);y=rng.randint(25,170);r=rng.randint(5,21)
            d.ellipse((x,y,x+r*2,y+r*2),outline='#162741',width=3)
            d.line((x,y,x+r,y+r*2),fill='#ba2039',width=2)
        d.text((30,196),'MVR 9427',font=font,fill='#162741')
        b=io.BytesIO();ref.save(b,format='PNG');raw=b.getvalue()
        poster=Image.new('RGB',(1300,1000),'#dde7ed')
        draw=ImageDraw.Draw(poster);draw.text((60,80),'LAYOUT 2026',font=font,fill='#253341')
        poster.paste(ref.resize((315,225),Image.Resampling.LANCZOS),(770,630));poster.save(docs/'opaque_logo.png')
        decoy=Image.new('RGB',(1000,800),'white');d=ImageDraw.Draw(decoy);d.rectangle((25,20,970,760),outline='#162741',width=6);d.text((200,300),'MVR 2026',font=font,fill='black');decoy.save(docs/'opaque_decoy.png')
        # Scope only this generated directory.
        make=lambda:LocalFiles(root/'state',discover=lambda mode:[(docs,'pictures')],max_entries=None,max_seconds=None)
        local=make();vision=FastVision();lib=ImageLibrary(local,vision)
        try:
            assert not lib.resume()
            local.set_scope('personal')
            start=time.perf_counter();lib.enable();report['index']=wait_index(lib);report['index_seconds']=time.perf_counter()-start
            assert report['index']['total']==68,report
            start=time.perf_counter();r=lib.query('幫我找汽車的照片');report['car_query_seconds']=time.perf_counter()-start
            assert r['scanned']==68 and 'opaque_old.jpg' in r['selected'],r
            report['car']={'scanned':r['scanned'],'candidates':r['selected'],'old_beyond_48':True}
            page1=lib.query('找出紅色背景的圖片')
            assert page1['scanned']==68 and page1['local_more'],page1
            page2=lib.query(continuation=True)
            matched={r['name'] for r in page1['local_results']+page2['local_results']}
            assert all(f'opaque_{i:03}.jpg' in matched for i in range(64))
            assert not ({r['id'] for r in page1['local_results']}&{r['id'] for r in page2['local_results']})
            report['pagination']={'page1':len(page1['local_results']),'page2':len(page2['local_results']),'all_64_known_red_images':True}
            r=lib.query('找出文字包含「春季優惠」的圖片',mode='ocr')
            assert r['selected']==['opaque_text.png'],r
            report['ocr']=r['selected']
            r=lib.query(mode='logo',reference=raw)
            assert r['selected']==['opaque_logo.png'],r
            report['logo']=r['selected'];report['logo_reason']=r['local_results'][0]['reason']
            rid=r['local_results'][0]['id'];assert ResultFiles(root/'state',local).get('local',rid,'download')['data']==(docs/'opaque_logo.png').read_bytes()
            lib.stop();lib.worker.join(8);local.close()
            local=make();vision=FastVision();lib=ImageLibrary(local,vision)
            assert lib.resume()
            # For unchanged rows, no image content computation is needed.
            def unexpected(*a,**k):raise AssertionError('unchanged image should not be recomputed')
            vision._image=unexpected
            report['restart_index']=wait_index(lib)
            r=lib.query('找出文字包含「春季優惠」的圖片',mode='ocr')
            assert r['selected']==['opaque_text.png']
            report['restart_reused']=True
            lib.stop();lib.worker.join(8);local.close()
            local=make();vision=FastVision();lib=ImageLibrary(local,vision);assert lib.resume()
            # Change an image; add new content; refresh metadata; verify old OCR doesn't persist.
            changed=docs/'opaque_text.png';im2=Image.new('RGB',(1000,350),'white');d=ImageDraw.Draw(im2);d.text((50,80),'冬季特賣',font=font,fill='black');im2.save(changed)
            deadline=time.monotonic()+10
            while local.state=='scanning' and time.monotonic()<deadline:time.sleep(.05)
            local.refresh()
            deadline=time.monotonic()+60
            while time.monotonic()<deadline:
                time.sleep(.3)
                r=lib.query('找出文字包含「冬季特賣」的圖片',mode='ocr')
                if r['selected']==['opaque_text.png']:break
            else:raise AssertionError('changed OCR not indexed')
            assert not lib.query('找出文字包含「春季優惠」的圖片',mode='ocr')['selected']
            report['changed_file_reindexed']=True
            lib.stop();lib.worker.join(8);local.set_scope(None)
            assert not local.db.exists()
            report['revoked_index_deleted']=True
        finally:
            lib.stop()
            if lib.worker:lib.worker.join(8)
            local.close()
    print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)
if __name__=='__main__':run()
