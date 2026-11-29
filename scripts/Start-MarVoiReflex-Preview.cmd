@echo off
setlocal
cd /d "%~dp0"
if not exist "MarVoiReflex-Search-Preview.exe" (
  echo Extract the complete ZIP first.
  pause
  exit /b 1
)
set "MVR_VERIFY_ONLY=1"
call "%~dp0download_preview_models.cmd"
if errorlevel 1 goto setup
set "MVR_VERIFY_ONLY="
goto launch
:setup
set "MVR_VERIFY_ONLY="
echo This preview needs local SenseVoice, Breeze2 and SigLIP 2 model weights.
echo Review the model terms before downloading:
echo https://huggingface.co/MediaTek-Research/Breeze2-VITS-onnx
echo https://huggingface.co/csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17
echo https://huggingface.co/google/siglip2-base-patch16-224
choice /m "Download and verify upstream model weights for local use"
if errorlevel 2 exit /b 0
call "%~dp0download_preview_models.cmd"
if errorlevel 1 goto fail
:launch
"MarVoiReflex-Search-Preview.exe" %*
if errorlevel 1 goto fail
exit /b 0
:fail
echo Startup or model setup failed. See the output above.
pause
exit /b 1
