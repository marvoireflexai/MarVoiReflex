#!/bin/bash
# ARM64 local-runtime fallback, distinct from the native frozen .app.
set -euo pipefail
umask 077
cd "$(dirname "$0")"
ROOT="$(pwd -P)"
OS="$(/usr/bin/sw_vers -productVersion)"
MAJOR="$(printf '%s' "$OS" | /usr/bin/cut -d. -f1)"
fail(){ printf '%s\n' "$*" >&2; exit 1; }
[[ "$MAJOR" =~ ^[0-9]+$ && "$MAJOR" -ge 14 ]] || fail "需要 macOS 14 或更新版本，目前為 $OS"
[[ "$(/usr/sbin/sysctl -n hw.optional.arm64 2>/dev/null || echo 0)" == 1 ]] || fail '此備用版僅限 Apple Silicon Mac。Intel 請使用獨立正式安裝包。'
[[ "$(/usr/bin/uname -m)" == arm64 ]] || fail '請使用原生 Apple Silicon Terminal 開啟，不使用 Rosetta。'
[[ -f "$ROOT/PACKAGE-SHA256.txt" ]] || fail '缺少封裝校驗清單；請重新完整解壓縮。'
printf '%s\n' 'MarVoiReflex v0.4.3 · Apple Silicon 本機執行環境預覽' \
  '不是 PyInstaller .app；已檢查 ARM64 原生依賴及最低 macOS 版本，尚未完成 macOS 實機驗收。' \
  '不需預裝 Python，不寫入系統 Python，不需要管理員權限。'
# Verify every shipped executable/dependency/source input before installation.
echo '正在核對執行環境、程式碼與套件雜湊…'
/usr/bin/shasum -a 256 -c PACKAGE-SHA256.txt > /dev/null || fail '檔案校驗失敗，請重新下載。'
export PYTHONNOUSERSITE=1
unset PYTHONHOME PYTHONPATH PYTHONUSERBASE VIRTUAL_ENV
export PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_INPUT=1 PIP_CONFIG_FILE=/dev/null
export MARVOI_ASSETS_ROOT="$ROOT"
export CROSSGEN_DATA_DIR="$HOME/Library/Application Support/MarVoiReflex/ARM64RuntimePreview"
# Preserve all pre-existing App data/indexes. This fallback uses its own data directory.
RUNTIME="$ROOT/runtime-arm64-31216"
PY="$RUNTIME/python/bin/python3.12"
if [[ ! -f "$RUNTIME/.mvr-ready" || ! -x "$PY" ]]; then
  [[ ! -e "$RUNTIME" ]] || fail '已有未完成的 runtime-arm64-31216 資料夾。請先將它改名，再重新啟動；不會覆蓋既有內容。'
  echo '首次啟動將在這個解壓資料夾內展開隨附 CPython，並離線安裝已校驗的 36 個套件。'
  echo '來源：Astral Python Build Standalone（CPython 3.12.16）及 PyPI；詳見 wheel-manifest.json。'
  printf '同意建立本機執行環境嗎？[y/N] '
  read -r answer
  case "$answer" in y|Y|yes|YES) ;; *) exit 0;; esac
  STAGE="$(/usr/bin/mktemp -d "$ROOT/.mvr-runtime.XXXXXX")"
  clean(){ if [[ -n "$STAGE" && "$STAGE" == "$ROOT"/.mvr-runtime.* && -d "$STAGE" ]]; then /bin/rm -rf "$STAGE"; fi; }
  trap clean EXIT
  /usr/bin/tar -xzf "$ROOT/python-arm64.tar.gz" -C "$STAGE"
  STAGE_PY="$STAGE/python/bin/python3.12"
  "$STAGE_PY" -s -E -c 'import sys,platform; assert sys.version_info[:3]==(3,12,16) and platform.machine()=="arm64"'
  "$STAGE_PY" -s -E -m pip --isolated install --no-index --no-input --disable-pip-version-check --only-binary=:all: --find-links "$ROOT/wheelhouse" --require-hashes -r "$ROOT/requirements.lock"
  "$STAGE_PY" -s -E -m pip --isolated check
  "$STAGE_PY" -s -E -c 'import numpy,onnxruntime,sherpa_onnx,cv2,rapidocr_onnxruntime,opencc,av,tokenizers,pypdf,requests,psutil; print("Native imports OK", onnxruntime.__version__)'
  printf '%s\n' 'ARM64 CPython 3.12.16 / locked wheels' > "$STAGE/.mvr-ready"
  [[ ! -e "$RUNTIME" ]] || fail '另一個程序已建立執行環境；請關閉後再啟動。'
  /bin/mv "$STAGE" "$RUNTIME"
  STAGE=''
  trap - EXIT
fi
"$PY" -s -E -c 'import sys,platform; assert sys.version_info[:3]==(3,12,16) and platform.machine()=="arm64"'
if ! /bin/bash "$ROOT/download_macos_preview_models.sh" --verify-only; then
  echo '首次使用需經同意下載約 1.05 GB 的 SenseVoice、Breeze2 與 SigLIP2 模型。'
  echo 'https://huggingface.co/csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17'
  echo 'https://huggingface.co/MediaTek-Research/Breeze2-VITS-onnx'
  echo 'https://huggingface.co/google/siglip2-base-patch16-224'
  printf '同意下載並驗證模型嗎？[y/N] '
  read -r answer
  case "$answer" in y|Y|yes|YES) /bin/bash "$ROOT/download_macos_preview_models.sh" --download;; *) exit 0;; esac
fi
echo '準備啟動。初次不會沿用其他版本的私人圖庫授權；可在交辦頁選擇展示資料夾。'
echo '若有錯誤，請保留 Terminal 錯誤訊息；不要停用 Gatekeeper 或修改系統安全設定。'
exec "$PY" -s -E "$ROOT/src/search_preview_entry.py" "$@"
