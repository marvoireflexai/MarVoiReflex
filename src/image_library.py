"""Opt-in persistent image index scoped to LocalFiles' authorized SQLite database.

No original images are copied. Revocation clears the database and cancels writes.
"""
import hashlib, json, threading, time, re, sqlite3
from pathlib import Path
import numpy as np
from fast_vision import REVISION as VISION_REV,subject
from image_features import ImageFeatures,REVISION as FEATURES_REV
from local_files import IMAGE,parse_query
from search_progress import SearchCancelled

REVISION=VISION_REV+'-'+FEATURES_REV
PAGE=50
SCHEMA="""CREATE TABLE IF NOT EXISTS image_content(
path TEXT PRIMARY KEY, mtime REAL NOT NULL, size INTEGER NOT NULL, revision TEXT NOT NULL,
digest TEXT, vector BLOB, ocr TEXT, ocr_ok INTEGER NOT NULL, pts BLOB, descriptors BLOB,
width INTEGER, height INTEGER, features_ok INTEGER NOT NULL, state TEXT NOT NULL)"""
VALID="i.mtime=f.mtime AND i.size=f.size AND i.revision=?"
def ocr_term(text):
    if not re.search(r'圖片|照片|相片|圖檔|海報|主視覺',text):return None
    m=re.search(r'(?:文字(?:包含|含有|有|出現)|字樣(?:包含|有)|寫著|寫有)\s*[「“"『]([^」”"』]{1,100})[」”"』]',text)
    if not m:m=re.search(r'(?:有|包含)\s*[「“"『]([^」”"』]{1,100})[」”"』]\s*(?:字樣|文字)',text)
    return m[1].strip() if m else None

class ImageLibrary:
    def __init__(self,local,vision):
        self.local=local;self.vision=vision;self.features=ImageFeatures()
        self.stop_event=threading.Event();self.worker=None
        self.enabled=False;self.last=None;self.snapshot={'enabled':False,'state':'disabled','total':0,'indexed':0,'ocr':0,'logo':0,'errors':0}
        self.failure=''
        self.generation=0
    def _table(self,c):
        c.execute(SCHEMA)
        c.execute("CREATE INDEX IF NOT EXISTS idx_image_digest ON image_content(digest,revision)")
        c.execute('CREATE TABLE IF NOT EXISTS image_settings(key TEXT PRIMARY KEY,value TEXT NOT NULL)')
    def _check(self,epoch):
        if self.stop_event.is_set() or not self.enabled or not self.local.mode or self.local.epoch!=epoch:
            raise SearchCancelled('圖片索引或授權範圍已變更。')
    def resume(self):
        with self.local.lock:
            if not self.local.mode:return False
            with self.local._db() as c:
                self._table(c)
                row=c.execute("SELECT value FROM image_settings WHERE key='consent'").fetchone()
            if row and row[0]=='yes':
                self.enabled=True;self._launch()
                return True
        return False
    def enable(self):
        with self.local.lock:
            if not self.local.mode:raise PermissionError('請先啟用本機檔案搜尋。')
            if not self.vision.available():raise ValueError('請先安裝圖片辨識模型。')
            with self.local._db() as c:
                self._table(c)
                c.execute("INSERT OR REPLACE INTO image_settings VALUES('consent','yes')")
                # Explicit retry of failed files; successful entries are not rebuilt.
                c.execute("DELETE FROM image_content WHERE state!='ready' OR ocr_ok=0 OR features_ok=0")
            self.enabled=True;self.last=None;self._launch()
            return self.status()
    def _launch(self):
        if self.worker and self.worker.is_alive():return
        self.stop_event.clear()
        self.snapshot=dict(self.snapshot,enabled=True,state='indexing')
        self.worker=threading.Thread(target=self._run,name='image-content-index',daemon=True);self.worker.start()
    def stop(self):
        self.stop_event.set();self.enabled=False;self.last=None;self.generation+=1
    def status(self):
        return dict(self.snapshot,enabled=self.enabled)
    def _counts(self,c):
        ex=sorted(IMAGE);marks=','.join('?' for _ in ex)
        row=c.execute(f"""SELECT count(*),sum(CASE WHEN i.state='ready' THEN 1 ELSE 0 END),
        sum(CASE WHEN i.ocr_ok=1 THEN 1 ELSE 0 END),sum(CASE WHEN i.features_ok=1 THEN 1 ELSE 0 END),
        sum(CASE WHEN i.state='error' OR i.ocr_ok=0 OR i.features_ok=0 THEN 1 ELSE 0 END)
        FROM files f LEFT JOIN image_content i ON i.path=f.path AND {VALID}
        WHERE f.ext IN ({marks})""",[REVISION,*ex]).fetchone()
        return dict(zip(('total','indexed','ocr','logo','errors'),map(lambda x:int(x or 0),row)))
    def _run(self):
        while not self.stop_event.is_set() and self.enabled:
            try:
                with self.local.lock:
                    if not self.local.mode:return
                    epoch=self.local.epoch;self._check(epoch)
                    with self.local._db() as c:
                        self._table(c)
                        if self.local.state=='complete':
                            c.execute("DELETE FROM image_content WHERE path NOT IN (SELECT path FROM files)")
                        ex=sorted(IMAGE);marks=','.join('?' for _ in ex)
                        rows=c.execute(f"""SELECT f.path,f.mtime,f.size FROM files f LEFT JOIN image_content i
                        ON i.path=f.path AND {VALID} WHERE f.ext IN ({marks}) AND i.path IS NULL
                        ORDER BY f.mtime DESC,f.path LIMIT 24""",[REVISION,*ex]).fetchall()
                        counts=self._counts(c)
                    self.snapshot=dict(counts,enabled=True,state='indexing' if rows or self.local.state=='scanning' else 'complete' if self.local.state=='complete' else 'partial')
                if not rows:
                    self.stop_event.wait(2);continue
                if not self.vision.load():raise RuntimeError(self.vision.error)
                for path,mtime,size in rows:
                    if self.stop_event.is_set():return
                    try:self._index_one(path,mtime,size,epoch)
                    except SearchCancelled:break
                    # Yield between files so interactive voice/search stays responsive.
                    if self.stop_event.wait(.015):return
            except SearchCancelled:continue
            except Exception as exc:
                self.failure=str(exc)[:180];self.snapshot=dict(self.snapshot,state='error',error=self.failure)
                self.stop_event.wait(3)
    def _index_one(self,path,mtime,size,epoch):
        with self.local.lock:
            self._check(epoch)
            try:
                p=self.local.checked(path);before=p.stat()
                if before.st_mtime!=mtime or before.st_size!=size:
                    with self.local._db() as c:c.execute('UPDATE files SET mtime=?,size=? WHERE path=?',(before.st_mtime,before.st_size,path))
                    return
                raw=self.local.read_bytes(p,32*1024**2)
                after=p.stat()
                if before.st_mtime_ns!=after.st_mtime_ns or before.st_size!=after.st_size:
                    with self.local._db() as c:c.execute('UPDATE files SET mtime=?,size=? WHERE path=?',(after.st_mtime,after.st_size,path))
                    return
            except (OSError,ValueError,PermissionError):
                self._write(path,mtime,size,epoch,None,None,None,0,b'',b'',0,0,0,'error');return
        digest=hashlib.sha256(raw).hexdigest()
        with self.local.lock:
            self._check(epoch)
            with self.local._db() as c:
                row=c.execute("SELECT vector,ocr,ocr_ok,pts,descriptors,width,height,features_ok FROM image_content WHERE digest=? AND revision=? AND state='ready' AND ocr_ok=1 AND features_ok=1 LIMIT 1",(digest,REVISION)).fetchone()
        if row:
            self._write(path,mtime,size,epoch,digest,*row,'ready');return
        try:
            with self.vision.lock:vec,_=self.vision._image(raw,digest)
            vector=np.asarray(vec,dtype='<f4').tobytes()
        except Exception:
            self._write(path,mtime,size,epoch,digest,None,None,0,b'',b'',0,0,0,'error');return
        try:ocr=self.features.normalize(self.features.read_text(raw));ocr_ok=1
        except Exception:ocr='';ocr_ok=0
        try:pts,desc,w,h=self.features.features(raw);features_ok=1
        except Exception:pts,desc,w,h=b'',b'',0,0;features_ok=0
        self._write(path,mtime,size,epoch,digest,vector,ocr,ocr_ok,pts,desc,w,h,features_ok,'ready')
    def _write(self,path,mtime,size,epoch,digest,vector,ocr,ocr_ok,pts,desc,w,h,features_ok,state):
        with self.local.lock:
            self._check(epoch)
            with self.local._db() as c:
                self._table(c)
                current=c.execute('SELECT mtime,size FROM files WHERE path=?',(path,)).fetchone()
                if current!=(mtime,size):return
                if state=='ready':
                    try:st=self.local.checked(path).stat()
                    except (OSError,PermissionError):return
                    if st.st_mtime!=mtime or st.st_size!=size:
                        c.execute('UPDATE files SET mtime=?,size=? WHERE path=?',(st.st_mtime,st.st_size,path));return
                c.execute('INSERT OR REPLACE INTO image_content VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    (path,mtime,size,REVISION,digest,vector,ocr,ocr_ok,pts,desc,w,h,features_ok,state))
    def _query_rows(self,q,mode,epoch,progress):
        where=['f.ext IN ('+','.join('?' for _ in IMAGE)+')',"i.state='ready'"]
        args=[REVISION,*sorted(IMAGE)]
        if q.get('scope'):where.append('f.folder=?');args.append(q['scope'])
        if q.get('drive'):where.append('f.drive=?');args.append(q['drive'])
        if q.get('lo') is not None:where.extend(['f.mtime>=?','f.mtime<?']);args.extend([q['lo'],q['hi']])
        extra={'semantic':'i.vector','ocr':'i.ocr','logo':'i.pts,i.descriptors,i.width,i.height'}[mode]
        if mode=='ocr':where.append('i.ocr_ok=1')
        if mode=='logo':where.append('i.features_ok=1')
        if mode=='semantic':where.append('i.vector IS NOT NULL')
        last=''
        while True:
            if progress:progress.check()
            with self.local.lock:
                self._check(epoch)
                with self.local._db() as c:
                    self._table(c)
                    rows=c.execute('SELECT f.path,f.name,f.ext,f.mtime,f.size,i.digest,'+extra+
                        ' FROM files f JOIN image_content i ON i.path=f.path AND '+VALID+
                        ' WHERE '+' AND '.join(where)+' AND f.path>? ORDER BY f.path LIMIT 256',args+[last]).fetchall()
            if not rows:break
            yield rows
            last=rows[-1][0]
    def query(self,text='',mode='semantic',reference=None,continuation=False,progress=None):
        if not self.enabled:raise ValueError('請先啟用持久圖片索引（含OCR與LOGO特徵）。')
        with self.local.lock:
            epoch=self.local.epoch;self._check(epoch)
        if continuation:
            if not self.last:raise ValueError('沒有可以繼續的圖片搜尋。')
            e,rows,offset,mode,scanned=self.last
            self._check(e)
            return self._page(e,rows,offset,mode,scanned,progress)
        self.last=None
        q=parse_query(text,True) if text else {}
        if mode=='semantic':
            if not self.vision.load():raise RuntimeError(self.vision.error)
            with self.vision.lock:positive,generic=self.vision._text(subject(text))
            direction=positive-generic
        elif mode=='ocr':
            term=self.features.normalize(ocr_term(text) or '')
            if not term:raise ValueError('請說：找出文字包含「春季優惠」的圖片。')
        elif mode=='logo':
            ref=self.features.features(reference,True)
            if len(ref[1])<128*10:raise ValueError('參考圖可辨識特徵太少；請提供清楚、較大且裁切至LOGO的圖片。')
        else:raise ValueError('未知圖片搜尋模式。')
        rows=[];scanned=0
        if progress:progress.begin(max(1,self.status().get('indexed',0)),'local')
        for batch in self._query_rows(q,mode,epoch,progress):
            scanned+=len(batch)
            if mode=='semantic':
                valid=[r for r in batch if r[6] and len(r[6])==768*4]
                if not valid:continue
                vectors=np.stack([np.frombuffer(r[6],dtype='<f4') for r in valid])
                for r,m in zip(valid,vectors@direction):
                    margin=float(m)
                    if margin>=.005:rows.append((margin,r[:6],'yes' if margin>=.012 else 'uncertain','圖片內容相似候選'))
                    if progress:progress.step({'match':'yes' if margin>=.012 else 'no','cached':True})
            elif mode=='ocr':
                for r in batch:
                    hit=term in (r[6] or '')
                    if hit:rows.append((1.,r[:6],'yes','OCR辨識文字符合：'+(ocr_term(text) or '')))
                    if progress:progress.step({'match':'yes' if hit else 'no','cached':True})
            else:
                for r in batch:
                    if progress:progress.check()
                    self._check(epoch)
                    hit=self.features.compare(ref,r[6:10])
                    if progress:progress.step({'cached':True})
                    if not hit:continue
                    with self.local.lock:
                        self._check(epoch)
                        try:
                            candidate=self.local.checked(r[0]);st=candidate.stat()
                            if st.st_mtime!=r[3] or st.st_size!=r[4]:continue
                            raw=self.local.read_bytes(candidate,32*1024**2)
                            if hashlib.sha256(raw).hexdigest()!=r[5]:continue
                        except (OSError,ValueError,PermissionError):continue
                    verified=self.features.verify_reference(reference,raw,hit['homography'])
                    if verified:
                        rows.append((hit['score']*verified['edge_f1'],r[:6],'yes',f"參考LOGO幾何及整體圖案吻合 · {hit['inliers']} 個幾何內點"))
        rows.sort(key=lambda x:(-x[0],x[1][0]))
        return self._page(epoch,rows,0,mode,scanned,progress)
    def _page(self,epoch,rows,offset,mode,scanned,progress):
        results=[];at=offset
        while at<len(rows) and len(results)<PAGE:
            if progress:progress.check()
            score,(path,name,ext,mtime,size,digest),match,reason=rows[at];at+=1
            with self.local.lock:
                self._check(epoch)
                try:
                    p=self.local.checked(path);st=p.stat()
                    if st.st_mtime!=mtime or st.st_size!=size:continue
                    # Revalidate the actual candidate bytes before issuing a result handle.
                    if hashlib.sha256(self.local.read_bytes(p,32*1024**2)).hexdigest()!=digest:continue
                    rid=self.local._remember(p,mtime,size)
                    results.append(dict(id=rid,name=name,path=path,match=match,reason=reason,mtime=mtime,size=size,visual_candidate=True,visual_margin=score))
                except (OSError,PermissionError,ValueError):continue
        self.last=(epoch,rows,at,mode,scanned) if at<len(rows) else None
        counts=self.status();partial=counts.get('state')!='complete' or counts.get('indexed',0)<counts.get('total',0) or counts.get('errors',0)>0
        engine={'semantic':self.vision.name+' 持久索引','ocr':'RapidOCR 文字索引','logo':'SIFT 參考圖幾何比對'}[mode]
        text=f'{engine}：已比對 {scanned} 張已索引圖片，相關候選共 {len(rows)} 張，本頁 {len(results)} 張。'
        if partial:text+=' 索引尚未完整或有無法處理的圖片，結果可能遺漏。'
        if self.last:text+=' 可繼續搜尋下一頁。'
        if mode!='ocr':text+=' 相似候選仍需確認，不保證物件或品牌身分。'
        return {'status':'searched','mode':'task','text':text,'visual_engine':engine,'selected':[r['name'] for r in results if r['match']=='yes'],
                'local_results':results,'local_more':bool(self.last),'scanned':scanned,'candidates':len(rows),'index_partial':partial}
