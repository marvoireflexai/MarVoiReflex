"""Local multilingual image-content retrieval using fixed SigLIP2 INT8 encoders.

Vectors and query cache are in memory and scoped to the current authorization.
Similarity is a retrieval heuristic, not an assertion of object identity.
"""
import os, re, io, hashlib, threading, sys
from collections import OrderedDict
from pathlib import Path
from app_paths import bundle_root

USE_FP32=sys.platform=='darwin' or os.environ.get('MARVOI_VISION_FP32')=='1'
VISION_FILE='onnx/vision_model.onnx' if USE_FP32 else 'onnx/vision_model_int8.onnx'
REVISION='ba1f3b0843f24bc5417d38e19c37b287d719b2f4'+('-fp32-vision' if USE_FP32 else '')
def subject(query):
    q=query.strip().rstrip('。！？?!， ')
    q=re.sub(r'^(?:(?:請|麻煩|可以|能不能|幫我|幫忙|先)\s*)*(?:找出|找一下|找找|找|搜尋|搜索|尋找|列出|查找|查詢|篩選|挑出)\s*','',q)
    q=re.sub(r'^(?:我(?:的)?電腦(?:裡面|裡|中|內)?(?:的)?|本機(?:的)?|全部|所有|昨天|今天|前天|本週|上週|本月|上個月|桌面|下載(?:資料夾)?|圖片資料夾|[A-Za-z]槽|的|有|包含|出現|拍到|依照圖片內容|按圖片內容)+','',q)
    q=re.sub(r'(?:的)?(?:照片|圖片|相片|圖檔|主視覺|海報|素材)(?:素材)?$','',q).strip('的 ，。')
    if not q or len(q)>160:raise ValueError('請指定要辨識的圖片內容，例如有汽車的照片。')
    return q

class FastVision:
    name='SigLIP 2 (FP32 vision / INT8 text)' if USE_FP32 else 'SigLIP 2 INT8'
    def __init__(self):
        self.root=Path(os.environ.get('MARVOI_VISION_DIR',str(bundle_root()/'assets'/'vision'/'siglip2')))
        self.lock=threading.RLock()
        self.text_session=None;self.image_session=None;self.tokenizer=None
        self.cache=OrderedDict();self.queries=OrderedDict()
        self.error=''
    def available(self):
        return all((self.root/p).is_file() for p in ('onnx/text_model_int8.onnx',VISION_FILE,'tokenizer.json'))
    def load(self):
        with self.lock:
            if self.text_session is not None and self.image_session is not None:return True
            try:
                if not self.available():raise FileNotFoundError('尚未安裝圖片辨識權重。')
                import onnxruntime as ort
                from tokenizers import Tokenizer
                so=ort.SessionOptions();so.intra_op_num_threads=min(4,max(1,os.cpu_count() or 2));so.inter_op_num_threads=1
                t=Tokenizer.from_file(str(self.root/'tokenizer.json'));t.enable_padding(length=64,pad_id=0,pad_token='<pad>');t.enable_truncation(max_length=64)
                a=ort.InferenceSession(str(self.root/'onnx/text_model_int8.onnx'),sess_options=so,providers=['CPUExecutionProvider'])
                b=ort.InferenceSession(str(self.root/VISION_FILE),sess_options=so,providers=['CPUExecutionProvider'])
                self.tokenizer=t;self.text_session=a;self.image_session=b;self.error=''
                return True
            except Exception as e:
                self.error=str(e);return False
    @staticmethod
    def unit(x):
        import numpy as np
        return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-8)
    def reset(self):
        with self.lock:self.cache.clear();self.queries.clear()
    def _text(self,q):
        import numpy as np
        if q in self.queries:
            self.queries.move_to_end(q);return self.queries[q]
        phrases=[f'一張{q}的照片',f'一張{q}的圖片','一張圖片']
        ids=np.asarray([self.tokenizer.encode(s).ids for s in phrases],dtype=np.int64)
        vectors=self.unit(self.text_session.run(['pooler_output'],{'input_ids':ids})[0])
        out=(self.unit(vectors[:2].mean(axis=0)),vectors[2])
        self.queries[q]=out
        if len(self.queries)>128:self.queries.popitem(last=False)
        return out
    def _image(self,data,digest):
        import numpy as np
        from PIL import Image,ImageOps
        if digest in self.cache:
            self.cache.move_to_end(digest);return self.cache[digest],True
        with Image.open(io.BytesIO(data)) as image:
            if image.width*image.height>40_000_000:raise ValueError('圖片尺寸超過辨識上限。')
            image=ImageOps.exif_transpose(image).convert('RGB').resize((224,224),Image.Resampling.BILINEAR)
            pixels=np.asarray(image,dtype=np.float32)/127.5-1
        pixels=np.ascontiguousarray(np.transpose(pixels,(2,0,1))[None])
        vec=self.unit(self.image_session.run(['pooler_output'],{'pixel_values':pixels})[0])[0]
        self.cache[digest]=vec
        if len(self.cache)>8192:self.cache.popitem(last=False)
        return vec,False
    def classify(self,path,query,expected_hash,data=None,check=None):
        # Callers supply verified bytes from an authorized file. No arbitrary path reads.
        check=check or (lambda:None)
        check()
        if data is None or len(data)>32*1024**2:raise ValueError('缺少已授權的圖片內容。')
        if hashlib.sha256(data).hexdigest()!=expected_hash:raise ValueError('圖片內容已變更。')
        if not self.load():raise RuntimeError(self.error)
        q=subject(query)
        with self.lock:
            check()
            vec,cached=self._image(data,expected_hash);positive,generic=self._text(q)
            score=float(vec@positive);margin=score-float(vec@generic)
            # Initial heuristic, evaluated on a small controlled set. Never a probability.
            match='yes' if margin>=.012 else 'uncertain' if margin>=.005 else 'no'
            result={'match':match,'reason':f'圖片內容向量比對：{q}（相關候選，請確認）','cached':cached,'similarity':score,'margin':margin,'engine':self.name}
        check()
        return result
