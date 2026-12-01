"""Native macOS search preview: build, exercise real local models, then package.
No speech/SigLIP2 weights or test fixtures are redistributed in the release.
"""
from pathlib import Path
import hashlib,importlib.metadata as md,json,os,platform,shutil,subprocess,sys,tempfile,zipfile
ROOT=Path(__file__).resolve().parents[1]
ARCH=platform.machine()
os.environ['MACOSX_DEPLOYMENT_TARGET']='14.0'
NAME='MarVoiReflex'
def run(*args,**kwargs):return subprocess.run([str(x) for x in args],check=True,**kwargs)
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def licenses(folder):
    target=folder/'third-party-licenses'
    for dist in md.distributions():
        key=(dist.metadata.get('Name') or '').replace('/','_').replace('\\','_')
        for item in dist.files or []:
            p=Path(str(item));name=p.name.lower()
            if not key or 'dist-info' not in str(item) or not name.startswith(('license','copying','notice')):continue
            source=dist.locate_file(item)
            if source.is_file():
                out=target/key/p.name;out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,out)
def test(script,log,env,*args):
    print('RUN',script,flush=True)
    proc=subprocess.run([sys.executable,str(ROOT/'scripts'/script),*map(str,args)],env=env,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    log.write_text(proc.stdout,encoding='utf-8');print(proc.stdout,flush=True)
    proc.check_returncode()
    for line in reversed(proc.stdout.splitlines()):
        if line.startswith('REPORT '):return json.loads(line[7:])
    try:return json.loads(proc.stdout)
    except ValueError:return {'passed':True,'log':log.name}
def main():
    if sys.platform!='darwin' or ARCH not in ('arm64','x86_64'):raise SystemExit('Native macOS runner required.')
    os.umask(0o077)
    dist=ROOT/'dist-macos';dist.mkdir(exist_ok=True)
    folder=dist/f'MarVoiReflex-macOS-{ARCH}'
    if folder.exists():raise RuntimeError('Clean build folder required.')
    folder.mkdir()
    report={'arch':ARCH,'macos':platform.mac_ver()[0],'success':False,'passed':[],'physical_microphone_tested':False,'notarized':False,'cpu_only':True}
    try:
        import onnxruntime,cv2,sherpa_onnx,psutil,av,opencc
        report['versions']={n:md.version(n) for n in ('onnxruntime','sherpa-onnx','sherpa-onnx-core','rapidocr_onnxruntime','opencv-python','av','pyinstaller')}
        report['runner_memory_bytes']=psutil.virtual_memory().total
        assert onnxruntime.__version__=='1.23.2' and cv2.__version__=='4.10.0' and av.__version__=='18.1.1'
        assert opencc.OpenCC('s2twp').convert('软件')=='軟體'
        run(sys.executable,ROOT/'scripts/build_ui.py')
        cmd=[sys.executable,'-m','PyInstaller','--noconfirm','--onedir','--windowed','--name',NAME,'--osx-bundle-identifier','ai.marvoireflex.searchpreview','--target-arch',ARCH,'--distpath',dist/'pyinstaller','--workpath',dist/'work','--specpath',dist,'--paths',ROOT/'src',
             '--collect-all','sherpa_onnx','--collect-data','opencc','--collect-data','faster_whisper','--collect-binaries','ctranslate2','--collect-all','pypdf','--collect-all','onnxruntime','--collect-all','tokenizers','--collect-all','rapidocr_onnxruntime','--collect-all','cv2','--collect-all','shapely','--hidden-import','pyclipper',
             '--copy-metadata','sherpa-onnx','--copy-metadata','sherpa-onnx-core','--collect-submodules','huggingface_hub','--copy-metadata','huggingface-hub']
        for n in ('torch','torchvision','tensorflow','transformers','PySide6','PyQt6','PyQt5','tkinter','matplotlib','pandas','scipy','IPython','pyarrow','pytest','webview','pythoncom','win32com','pythonnet','native_shell','moonshine_voice','ctranslate2.converters','ctranslate2.specs'):cmd+=['--exclude-module',n]
        # Generate the BUNDLE spec, then use the console bootloader inside it.
        make_cmd=[sys.executable,'-m','PyInstaller.utils.cliutils.makespec',*cmd[3:]]
        for opt in ('--distpath','--workpath'):
            at=make_cmd.index(opt);del make_cmd[at:at+2]
        make_cmd.remove('--noconfirm')
        run(*make_cmd,ROOT/'src/search_preview_entry.py',cwd=ROOT)
        spec=dist/'MarVoiReflex.spec'
        source=spec.read_text(encoding='utf-8')
        assert 'BUNDLE(' in source and 'console=False' in source
        source=source.replace('console=False','console=True')
        assert "bundle_identifier='ai.marvoireflex.searchpreview'" in source
        source=source.replace("bundle_identifier='ai.marvoireflex.searchpreview'","bundle_identifier='ai.marvoireflex.searchpreview', info_plist={'LSMinimumSystemVersion':'14.0'}")
        spec.write_text(source,encoding='utf-8')
        run(sys.executable,'-m','PyInstaller','--noconfirm','--distpath',dist/'pyinstaller','--workpath',dist/'work',spec,cwd=ROOT)
        app=folder/'MarVoiReflex.app';shutil.move(str(dist/'pyinstaller/MarVoiReflex.app'),str(app))
        exe=app/'Contents/MacOS/MarVoiReflex'
        run('/usr/bin/codesign','--verify','--deep','--strict',app)
        run('/usr/bin/lipo',exe,'-verify_arch',ARCH)
        report['passed'].append('native_bundle_and_architecture')
        from check_macos_minimum import check
        report['macos14_static_compatibility']=check(app)
        report['passed'].append('macos14_binary_minimum_audit')
        report['exe_sha256']=sha(exe)
        shutil.copytree(ROOT/'web',folder/'web')
        for p in ('LICENSE','THIRD_PARTY_NOTICES.md'):shutil.copy2(ROOT/p,folder/p)
        shutil.copy2(ROOT/'docs/macos-search-preview.md',folder/'README-macOS.md')
        shutil.copy2(ROOT/'docs/v04-preview.md',folder/'README-v04.md')
        for p in ('MarVoiReflex-Install.command','MarVoiReflex-Microphone.command','MarVoiReflex-Diagnose.command','download_macos_preview_models.sh'):
            f=folder/p;shutil.copy2(ROOT/'scripts'/p,f);f.chmod(0o755)
        (folder/'architecture.txt').write_text(ARCH+'\n',encoding='ascii')
        licenses(folder)
        run('/bin/bash',folder/'download_macos_preview_models.sh','--download')
        run('/bin/bash',folder/'download_macos_preview_models.sh','--verify-only')
        report['passed'].append('upstream_weight_hashes')
        run(exe,'--diagnose')
        report['native_diagnostic_passed']=True
        with tempfile.TemporaryDirectory() as d:
            font=Path(d)/'NotoSansTC.ttf'
            # Only used for generating isolated OCR/logo fixtures; never put into release.
            run('/usr/bin/curl','--fail','--location','--retry','3','--output',font,'https://raw.githubusercontent.com/google/fonts/b950a7257470b900078f2bf3223823a8602de7e1/ofl/notosanstc/NotoSansTC%5Bwght%5D.ttf')
            raw=font.read_bytes()
            assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()=='82943579ad39c281212df8f14ac999824694a6ab','Fixture font git blob mismatch'
            env=dict(os.environ,PYTHONUTF8='1',MVR_TEST_FONT=str(font),MARVOI_ASSETS_ROOT=str(folder))
            for key in ('CROSSGEN_DATA_DIR','MARVOI_ASR_DIR','MARVOI_TTS_DIR','MARVOI_VISION_DIR','MARVOI_SENSEVOICE_DIR','MARVOI_MOONSHINE_DIR','MARVOI_ALLOW_SAPI'):
                env.pop(key,None)
            for label,script,args in [
                ('file_document_voice','test_search_preview_api.py',('--exe',exe)),
                ('image_voice_thumbnail','test_visual_search_v04.py',('--exe',exe,'--browser')),
                ('ocr_logo_and_microphone_ui','test_image_index_api_v042.py',('--exe',exe,'--browser')),
                ('persistent_index_68_fixture','test_image_library_v042.py',()),
                ('scoped_search_and_large_ui','test_v043_presentation.py',('--exe',exe,'--browser')),
            ]:
                report[label]=test(script,dist/f'validation-{ARCH}-{label}.log',env,*args)
                report['passed'].append(label)
        # Test assets are not shipped. OCR model weights packaged by the licensed RapidOCR wheel are retained.
        shutil.rmtree(folder/'assets')
        run('/usr/bin/codesign','--verify','--deep','--strict',app)
        assert list(app.rglob('ch_PP-OCRv4_rec_infer.onnx')),'Missing bundled OCR model'
        archive=dist/f'MarVoiReflex-v0.4.3-macOS-{ARCH}.zip'
        run('/usr/bin/ditto','-c','-k','--sequesterRsrc','--keepParent',folder,archive)
        with zipfile.ZipFile(archive) as z:
            assert z.testzip() is None
            assert not any(n.endswith(('/text_model_int8.onnx','/vision_model_int8.onnx','/vision_model.onnx','/model.int8.onnx','/breeze2-vits.onnx')) for n in z.namelist())
        assert archive.stat().st_size<2_000_000_000
        report['archive_sha256']=sha(archive);report['archive_bytes']=archive.stat().st_size
        (dist/f'SHA256SUMS-{ARCH}.txt').write_text(report['archive_sha256']+'  '+archive.name+'\n',encoding='ascii')
        report['passed'].append('verified_archive_without_external_weights')
        report['success']=True
    finally:
        (dist/f'validation-{ARCH}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
