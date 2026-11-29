"""Explicit, opt-in setup for model assets, never a runtime network dependency."""
import argparse
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--app-root',required=True,type=Path)
    p.add_argument('--asr',choices=['turbo','medium','none'],default='turbo')
    p.add_argument('--vision',action='store_true',help='Download local SigLIP 2 image and text encoders.')
    p.add_argument('--sensevoice',action='store_true',help='Download the fast multilingual local ASR model.')
    p.add_argument('--tts',action='store_true',help='Download upstream Breeze2 model after reviewing upstream terms.')
    args=p.parse_args()
    from huggingface_hub import snapshot_download
    root=args.app_root.resolve()/'assets'
    if args.vision:
        snapshot_download('onnx-community/siglip2-base-patch16-224-ONNX',revision='ba1f3b0843f24bc5417d38e19c37b287d719b2f4',local_dir=root/'vision'/'siglip2',allow_patterns=['onnx/text_model_int8.onnx','onnx/vision_model_int8.onnx','tokenizer.json','README.md'])
    if args.sensevoice:
        snapshot_download('csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17',revision='2365baeacb507f821a0c8120fcee3d484dba7a07',local_dir=root/'asr'/'sensevoice-small',allow_patterns=['model.int8.onnx','tokens.txt','LICENSE','README.md'])
    if args.tts:
        print('Review terms at https://huggingface.co/MediaTek-Research/Breeze2-VITS-onnx ; no model redistribution is performed.')
        snapshot_download('MediaTek-Research/Breeze2-VITS-onnx', revision='4592eb1dc4222707c7a6482d3df4bc263c441041',
            local_dir=root/'tts'/'breeze2',
            allow_patterns=['breeze2-vits.onnx','tokens.txt','lexicon.txt','README.md'])
    if args.asr!='none':
        repo={'turbo':'mobiuslabsgmbh/faster-whisper-large-v3-turbo',
              'medium':'Systran/faster-whisper-medium'}[args.asr]
        name='faster-whisper-large-v3-turbo' if args.asr=='turbo' else 'faster-whisper-medium'
        snapshot_download(repo, revision='0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf' if args.asr=='turbo' else None, local_dir=root/'asr'/name,
            allow_patterns=['*.json','*.bin','*.txt','*.model','README.md','LICENSE*'])
    print('Setup finished. Restart MarVoiReflex to load the installed local weights.')
if __name__=='__main__':
    main()
