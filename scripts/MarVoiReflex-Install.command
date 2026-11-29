#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
EXE="$PWD/MarVoiReflex.app/Contents/MacOS/MarVoiReflex"
if [[ ! -x "$EXE" ]]; then echo '請完整解壓縮對應架構 ZIP，保留 .app 與啟動工具在同一資料夾。'; exit 1; fi
if [[ "$(/usr/bin/uname -m)" != "$(cat architecture.txt)" ]]; then
  echo "此版本的 CPU 架構為 $(cat architecture.txt)，請下載符合您 Mac 的版本。"
  exit 1
fi
if ! /bin/bash ./download_macos_preview_models.sh --verify-only; then
  echo '首次使用需下載約 1.05 GB 語音與圖片模型。OCR 已內建。'
  echo '模型來源：SenseVoice、Breeze2-VITS、SigLIP 2；權重由上游下載而非隨 App 重散布。'
  echo 'https://huggingface.co/MediaTek-Research/Breeze2-VITS-onnx'
  echo 'https://huggingface.co/csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17'
  echo 'https://huggingface.co/google/siglip2-base-patch16-224'
  printf '同意下載並在本機使用嗎？[y/N] '
  read -r answer
  case "$answer" in y|Y|yes|YES) /bin/bash ./download_macos_preview_models.sh --download;; *) exit 0;; esac
fi
echo '啟動本機瀏覽器介面。搜尋與推論不需雲端 API。'
exec "$EXE" "$@"
