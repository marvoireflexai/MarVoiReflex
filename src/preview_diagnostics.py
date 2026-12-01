"""Minimal runtime diagnostics without accessing the user's search scope."""
import importlib,json,platform,sys
def run():
    report={'platform':platform.system(),'os_version':platform.mac_ver()[0] if sys.platform=='darwin' else platform.release(),'architecture':platform.machine(),'python':platform.python_version(),'imports':{},'models':{}}
    for module in ('numpy','onnxruntime','sherpa_onnx','cv2','rapidocr_onnxruntime','opencc','av','tokenizers','pypdf'):
        try:
            m=importlib.import_module(module)
            report['imports'][module]={'ok':True,'version':getattr(m,'__version__',None)}
        except Exception as e:report['imports'][module]={'ok':False,'error_type':type(e).__name__}
    for name,mod,cls in [('speech_recognition','fast_asr','FastASR'),('neural_voice','neural_voice','NeuralVoice'),('vision','fast_vision','FastVision')]:
        try:
            engine=getattr(importlib.import_module(mod),cls)()
            report['models'][name]={'loaded':bool(engine.load())}
        except Exception as e:report['models'][name]={'loaded':False,'error_type':type(e).__name__}
    print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)
    return 0 if all(v['ok'] for v in report['imports'].values()) and all(v['loaded'] for v in report['models'].values()) else 1
