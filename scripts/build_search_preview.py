"""Windows-only frozen preview, without LLM weights or network dependencies at runtime."""
import sys,os,subprocess,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if os.name!='nt':raise SystemExit('Windows x64 required')
subprocess.run([sys.executable,str(ROOT/'scripts/build_ui.py')],check=True)
name='MarVoiReflex-Search-Preview'
cmd=[sys.executable,'-m','PyInstaller','--noconfirm','--onedir','--console','--name',name,
     '--contents-directory','runtime','--distpath',str(ROOT/'dist/search-preview'),
     '--workpath',str(ROOT/'build/search-preview'),'--specpath',str(ROOT/'build'),
     '--paths',str(ROOT/'src'),'--icon',str(ROOT/'web/voice/brand.ico'),
     '--collect-all','sherpa_onnx','--collect-data','opencc','--collect-data','faster_whisper',
     '--collect-binaries','ctranslate2','--collect-all','pypdf','--collect-all','onnxruntime','--collect-all','tokenizers','--collect-all','rapidocr_onnxruntime','--collect-all','cv2','--collect-all','shapely','--hidden-import','pyclipper',
     '--hidden-import','pythoncom','--hidden-import','win32com.client',
     '--copy-metadata','sherpa-onnx','--copy-metadata','sherpa-onnx-core','--collect-submodules','huggingface_hub','--copy-metadata','huggingface-hub']
for n in ['torch','tensorflow','transformers','PySide6','PyQt6','PyQt5','tkinter','matplotlib','pandas','scipy','IPython','pyarrow','pytest','webview','moonshine_voice','rapidocr_onnxruntime','ctranslate2.converters','ctranslate2.specs']:
    cmd+=['--exclude-module',n]
subprocess.run(cmd+[str(ROOT/'src/search_preview_entry.py')],cwd=ROOT,check=True)
out=ROOT/'dist/search-preview'/name
shutil.copytree(ROOT/'web',out/'web',dirs_exist_ok=True)
for p in ('LICENSE','THIRD_PARTY_NOTICES.md'):
    shutil.copy2(ROOT/p,out/p)
shutil.copy2(ROOT/'docs/v04-preview.md',out/'README.md')
for p in ('Start-MarVoiReflex-Preview.cmd','Start-Microphone-Acceptance.cmd','download_preview_models.cmd'):
    shutil.copy2(ROOT/'scripts'/p,out/p)
# Include dependency license files from installed wheels.
import importlib.metadata as md
licenses=out/'third-party-licenses'
for dist in md.distributions():
    key=(dist.metadata.get('Name') or '').replace('/','_').replace('\\','_')
    if not key:continue
    for f in dist.files or []:
        n=Path(str(f)).name.lower()
        if not (n.startswith(('license','copying','notice')) and 'dist-info' in str(f)):continue
        source=dist.locate_file(f)
        if source.is_file():
            target=licenses/key/Path(str(f)).name
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(source,target)
print(out)
