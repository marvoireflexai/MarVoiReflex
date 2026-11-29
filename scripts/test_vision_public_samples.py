"""Small independent public image check. No personal files are accessed."""
from pathlib import Path
import hashlib, sys, time, json, tempfile
import requests
from PIL import Image
import io
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from fast_vision import FastVision
ROOT='https://raw.githubusercontent.com/scikit-image/scikit-image/v0.24.0/skimage/data/'
FILES={'A1':'astronaut.png','B2':'chelsea.png','C3':'coffee.png','D4':'rocket.jpg'}
QUERIES=[('找出有太空人的照片','A1'),('幫我找貓的照片','B2'),('幫我找咖啡的照片','C3'),('幫我找火箭的照片','D4')]
def main():
    v=FastVision();assert v.load(),v.error
    images={}
    for name,f in FILES.items():
        r=requests.get(ROOT+f,timeout=30);r.raise_for_status()
        with Image.open(io.BytesIO(r.content)) as im:
            out=io.BytesIO();im.convert('RGB').save(out,format='JPEG',quality=92);images[name]=out.getvalue()
    report=[]
    for query,expected in QUERIES:
        rows=[]
        for name,raw in images.items():
            t=time.perf_counter();result=v.classify(Path(name+'.jpg'),query,hashlib.sha256(raw).hexdigest(),raw)
            rows.append(dict(name=name,margin=result['margin'],match=result['match'],seconds=time.perf_counter()-t))
        rows.sort(key=lambda r:r['margin'],reverse=True)
        report.append(dict(query=query,expected=expected,top=rows[0]['name'],candidates=[r['name'] for r in rows if r['match']!='no'],rows=rows))
    print(json.dumps({'public_source':ROOT,'fixtures':FILES,'results':report},ensure_ascii=False,indent=2),flush=True)
if __name__=='__main__':main()
