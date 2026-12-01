#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
EXE="$PWD/MarVoiReflex.app/Contents/MacOS/MarVoiReflex"
if [[ ! -x "$EXE" ]]; then echo '請完整解壓縮對應架構 ZIP，保留 .app 與啟動工具在同一資料夾。'; exit 1; fi
OS="$(/usr/bin/sw_vers -productVersion)"
MAJOR="$(echo "$OS" | cut -d. -f1)"
HW=x86_64
if [[ "$(/usr/sbin/sysctl -n hw.optional.arm64 2>/dev/null || echo 0)" == 1 ]]; then HW=arm64; fi
PACKAGE="$(cat architecture.txt)"
fail(){ echo "$1"; echo '請執行 MarVoiReflex-Diagnose.command 取得診斷報告。'; exit 1; }
[[ "$MAJOR" -ge 14 ]] || fail "需要 macOS 14 或更新版本，目前為 $OS。"
[[ "$HW" == "$PACKAGE" ]] || fail "此包為 $PACKAGE，但 Mac 硬體為 $HW。請下載對應架構。"
if ! /usr/bin/codesign --verify --deep --strict "$PWD/MarVoiReflex.app" >/dev/null 2>&1; then fail 'App 完整性或簽署驗證失敗，請重新完整下載及解壓縮。'; fi
trap 'echo "啟動未完成；請執行 MarVoiReflex-Diagnose.command。"' ERR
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
"$EXE" "$@" || fail "應用程式啟動失敗。請檢查 macOS 安全提示，不需停用 Gatekeeper。"
