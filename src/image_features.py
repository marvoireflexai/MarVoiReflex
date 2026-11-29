"""Local OCR and reference-mark feature matching; no network inference."""
import io, re, threading, unicodedata
import numpy as np
from PIL import Image, ImageOps

REVISION='rapidocr1.4.4-sift-u8-v1'
def image_pixels(raw,max_side=1600):
    if not raw or len(raw)>32*1024**2:raise ValueError('圖片超過32MB或為空')
    with Image.open(io.BytesIO(raw)) as im:
        if im.width*im.height>40_000_000:raise ValueError('圖片像素超出上限')
        im=ImageOps.exif_transpose(im).convert('RGB')
        im.thumbnail((max_side,max_side),Image.Resampling.LANCZOS)
        return np.ascontiguousarray(np.asarray(im))

class ImageFeatures:
    def __init__(self):
        self.ocr=None;self.converter=None;self.lock=threading.RLock()
    def normalize(self,text):
        from opencc import OpenCC
        with self.lock:
            if self.converter is None:self.converter=OpenCC('t2s')
            s=self.converter.convert(unicodedata.normalize('NFKC',text).casefold())
        return re.sub(r'[\W_]+','',s)
    def read_text(self,raw):
        import cv2
        with self.lock:
            if self.ocr is None:
                from rapidocr_onnxruntime import RapidOCR
                self.ocr=RapidOCR(intra_op_num_threads=2,inter_op_num_threads=1,print_verbose=False)
            pixels=image_pixels(raw,2000)
            rows,_=self.ocr(cv2.cvtColor(pixels,cv2.COLOR_RGB2BGR))
        return '\n'.join(str(r[1]) for r in (rows or []) if len(r)>=3 and float(r[2])>=.55)[:16000]
    @staticmethod
    def features(raw,reference=False):
        import cv2
        cv2.setNumThreads(2)
        rgb=image_pixels(raw,1600 if not reference else 1000)
        gray=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
        # SIFT is robust to scale and rotation. Quantized 128D descriptors are stored.
        sift=cv2.SIFT_create(nfeatures=500 if not reference else 700,contrastThreshold=.018)
        kp,desc=sift.detectAndCompute(gray,None)
        if desc is None:return b'',b'',gray.shape[1],gray.shape[0]
        pts=np.asarray([k.pt for k in kp],dtype='<f4')
        desc=np.clip(np.rint(desc),0,255).astype(np.uint8)
        return pts.tobytes(),desc.tobytes(),gray.shape[1],gray.shape[0]
    @staticmethod
    def compare(ref,target):
        import cv2
        p1,d1,w1,h1=ref;p2,d2,w2,h2=target
        if len(d1)<128*10 or len(d2)<128*10:return None
        a=np.frombuffer(d1,dtype=np.uint8).reshape(-1,128).astype(np.float32)
        b=np.frombuffer(d2,dtype=np.uint8).reshape(-1,128).astype(np.float32)
        x=np.frombuffer(p1,dtype='<f4').reshape(-1,2)
        y=np.frombuffer(p2,dtype='<f4').reshape(-1,2)
        if len(a)!=len(x) or len(b)!=len(y):return None
        pairs=cv2.BFMatcher(cv2.NORM_L2).knnMatch(a,b,k=2)
        good=[m for m,n in (p for p in pairs if len(p)==2) if m.distance<.72*n.distance]
        # Unique target matches, then geometric verification, not just semantic similarity.
        unique={}
        for m in sorted(good,key=lambda m:m.distance):unique.setdefault(m.trainIdx,m)
        good=list(unique.values())
        if len(good)<10:return None
        src=np.asarray([x[m.queryIdx] for m in good],dtype=np.float32)
        dst=np.asarray([y[m.trainIdx] for m in good],dtype=np.float32)
        H,mask=cv2.findHomography(src,dst,cv2.RANSAC,4.0,maxIters=2000,confidence=.995)
        if H is None or mask is None:return None
        keep=mask.ravel().astype(bool);n=int(keep.sum());ratio=n/len(good)
        if n<10 or ratio<.55:return None
        hull=cv2.convexHull(src[keep]);coverage=cv2.contourArea(hull)/max(1,w1*h1)
        corners=np.array([[[0.,0.],[w1,0.],[w1,h1],[0.,h1]]],dtype=np.float32)
        polygon=cv2.perspectiveTransform(corners,H)[0]
        if not np.isfinite(polygon).all() or not cv2.isContourConvex(polygon):return None
        area=abs(cv2.contourArea(polygon))
        if coverage<.035 or area<400 or area>1.1*w2*h2:return None
        if np.any(polygon[:,0]<-.1*w2) or np.any(polygon[:,0]>1.1*w2) or np.any(polygon[:,1]<-.1*h2) or np.any(polygon[:,1]>1.1*h2):return None
        return {'inliers':n,'inlier_ratio':round(ratio,3),'reference_coverage':round(coverage,3),'score':n*ratio,'homography':H}

    @staticmethod
    def verify_reference(reference, target, H):
        """Require a geometrically aligned whole reference patch, not shared lettering."""
        import cv2
        ref=cv2.cvtColor(image_pixels(reference,1000),cv2.COLOR_RGB2GRAY)
        dst=cv2.cvtColor(image_pixels(target,1600),cv2.COLOR_RGB2GRAY)
        h,w=ref.shape
        if not np.isfinite(H).all() or abs(np.linalg.det(H))<1e-9:return None
        aligned=cv2.warpPerspective(dst,np.linalg.inv(H),(w,h),flags=cv2.INTER_LINEAR,borderValue=127)
        a=cv2.GaussianBlur(ref,(3,3),0);b=cv2.GaussianBlur(aligned,(3,3),0)
        if a.std()<5 or b.std()<5:return None
        corr=float(cv2.matchTemplate(b,a,cv2.TM_CCOEFF_NORMED)[0,0])
        ea=cv2.Canny(a,45,120)>0;eb=cv2.Canny(b,45,120)>0
        kernel=np.ones((5,5),np.uint8)
        if ea.sum()<100 or eb.sum()<100:return None
        rec=float((ea&(cv2.dilate(eb.astype(np.uint8),kernel)>0)).sum()/ea.sum())
        prec=float((eb&(cv2.dilate(ea.astype(np.uint8),kernel)>0)).sum()/eb.sum())
        f1=2*prec*rec/max(1e-6,prec+rec)
        # Both appearance and edge-layout checks must pass. Strict mode may miss
        # recolored, cropped, obscured or very small logos; do not infer identity.
        if corr<.55 or f1<.62 or rec<.60:return None
        return {'correlation':corr,'edge_f1':f1,'edge_recall':rec}
