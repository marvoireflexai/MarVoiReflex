@echo off
setlocal
cd /d "%~dp0.."
where py >nul 2>nul
if errorlevel 1 (
  echo Python 3.12 x64 is required. Install it from https://www.python.org/downloads/
  pause
  exit /b 1
)
py -3.12 -c "import struct; assert struct.calcsize('P') == 8" || goto fail
if not exist ".venv-search\Scripts\python.exe" (
  py -3.12 -m venv .venv-search || goto fail
)
set "PY=.venv-search\Scripts\python.exe"
if not exist ".venv-search\mvr-preview-v042-ready" (
  "%PY%" -m pip install -r requirements-search-preview.txt || goto fail
  echo This preview downloads SenseVoice, Breeze2 and SigLIP 2 model weights from upstream Hugging Face.
  echo Review model terms at:
  echo https://huggingface.co/MediaTek-Research/Breeze2-VITS-onnx
  echo https://huggingface.co/csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17
  choice /m "Download these models for local use"
  if errorlevel 2 exit /b 0
  "%PY%" scripts\setup_voice_v04.py --app-root "." --asr none --sensevoice --tts --vision || goto fail
  echo ready> ".venv-search\mvr-preview-v042-ready"
)
set "MARVOI_ASSETS_ROOT=%CD%"
set "CROSSGEN_DATA_DIR=%LOCALAPPDATA%\MVR-Search-Preview"
"%PY%" src\main.py --search-only
if errorlevel 1 goto fail
exit /b 0
:fail
echo Preview startup failed. Review the output above.
pause
exit /b 1
