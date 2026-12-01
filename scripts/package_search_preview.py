from pathlib import Path
import zipfile, hashlib, json
ROOT=Path(__file__).resolve().parents[1]
dist=ROOT/'dist/search-preview/MarVoiReflex-Search-Preview'
out=ROOT/'dist/search-preview/MarVoiReflex-v0.4.3-presentation-Windows-x64.zip'
assert (dist/'MarVoiReflex-Search-Preview.exe').is_file()
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
    for p in sorted(dist.rglob('*')):
        rel=p.relative_to(dist)
        if rel.parts[0] in ('assets','Data-MarVoiVoice') or not p.is_file():continue
        z.write(p,arcname=Path(dist.name)/rel)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    assert any(n.endswith('ch_PP-OCRv4_rec_infer.onnx') for n in z.namelist()),'OCR model missing'
    assert not any(n.startswith('MarVoiReflex-Search-Preview/assets/') or n.endswith(('.gguf','model.int8.onnx','breeze2-vits.onnx','text_model_int8.onnx','vision_model_int8.onnx','vision_model.onnx')) for n in z.namelist())
with out.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
(out.parent/'SHA256SUMS.txt').write_text(digest+'  '+out.name+'\n',encoding='ascii')
print(json.dumps({'zip':out.name,'bytes':out.stat().st_size,'sha256':digest,'external_speech_vision_weights_included':False,'ocr_weights_bundled':True},indent=2))
