#!/bin/bash
set -u
umask 077
cd "$(dirname "$0")"
REPORT="$PWD/MarVoiReflex-Diagnostic.txt"
EXE="$PWD/MarVoiReflex.app/Contents/MacOS/MarVoiReflex"
{
  echo 'MarVoiReflex v0.4.3 startup diagnostic'
  echo "macOS: $(/usr/bin/sw_vers -productVersion)"
  echo "Shell architecture: $(/usr/bin/uname -m)"
  echo "Apple Silicon hardware: $(/usr/sbin/sysctl -n hw.optional.arm64 2>/dev/null || echo 0)"
  echo "Package architecture: $(cat architecture.txt 2>/dev/null || echo missing)"
  echo 'Executable architecture:'
  /usr/bin/lipo -archs "$EXE" 2>/dev/null || echo 'Cannot inspect executable'
  echo 'Code signature:'
  if /usr/bin/codesign --verify --deep --strict "$PWD/MarVoiReflex.app" >/dev/null 2>&1; then echo 'Valid ad-hoc signature'; else echo 'Signature verification failed'; fi
  echo 'Model checks:'
  if /bin/bash ./download_macos_preview_models.sh --verify-only >/dev/null 2>&1; then echo 'Model SHA256 checks passed'; else echo 'Models missing or incomplete'; fi
  echo 'Native executable and model load checks:'
  "$EXE" --diagnose 2>&1
  echo "Diagnostic exit: $?"
} > "$REPORT"
echo '已建立 MarVoiReflex-Diagnostic.txt。請確認內容後再提供給開發者。'
echo '此報告不讀取私人檔案清單、搜尋內容或本機連線權杖。'
/usr/bin/open -R "$REPORT"
