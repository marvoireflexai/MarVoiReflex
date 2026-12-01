#!/bin/bash
# Read-only compatibility probe for the published v0.4.2 and v0.4.3 Mac packages.
# Run beside MarVoiReflex.app. No private-file scan, download, or security changes.
set -u
umask 077
cd "$(dirname "$0")" || exit 1
ROOT="$(pwd -P)"
APP="$ROOT/MarVoiReflex.app"
EXE="$APP/Contents/MacOS/MarVoiReflex"
REPORT="$ROOT/MarVoiReflex-Compatibility-$(/bin/date +%Y%m%d-%H%M%S).txt"
if [[ ! -x "$EXE" ]]; then
  printf '%s\n' '請把此診斷工具放在完整解壓後的 MarVoiReflex.app 同一資料夾內，再執行。'
  exit 1
fi
if ! (set -o noclobber; : > "$REPORT"); then
  echo '無法建立報告；請將完整解壓資料夾移到有寫入權限的位置。'
  exit 1
fi
TMP="$(/usr/bin/mktemp -d "${TMPDIR:-/tmp}/mvr-compat.XXXXXX")" || exit 1
PID=''
SESSION=''
ORIGIN=''
KEY=''
export MVR_DIAG_HOME="$HOME" MVR_DIAG_PACKAGE="$ROOT"
redact() {
  /usr/bin/perl -pe 's/\Q$ENV{MVR_DIAG_PACKAGE}\E/<PACKAGE>/g; s/\Q$ENV{MVR_DIAG_HOME}\E/<HOME>/g; s{[?&]launch=[^&\s]+}{?launch=<redacted>}g; s/[0-9a-fA-F]{32,}/<redacted-id>/g'
}
finish() {
  if [[ -n "$PID" ]]; then
    if [[ -n "$ORIGIN" && -n "$KEY" ]] && /bin/kill -0 "$PID" 2>/dev/null; then
      /usr/bin/curl -fsS --noproxy '*' --max-time 4 -H "X-MarVoi-Key: $KEY" -H 'Content-Type: application/json' -d '{}' "$ORIGIN/api/shutdown" >/dev/null 2>&1 || true
      for ((i=0;i<6;i++)); do /bin/kill -0 "$PID" 2>/dev/null || break; /bin/sleep 1; done
    fi
    if /bin/kill -0 "$PID" 2>/dev/null; then /bin/kill "$PID" 2>/dev/null || true; fi
    wait "$PID" 2>/dev/null || true
  fi
  # Delete only our newly created private temp directory; keep the isolated
  # synthetic session in its normal location (never delete existing user data).
  /bin/rm -rf "$TMP"
  echo '報告已建立；確認內容後傳給開發者。'
  echo '不含私人檔案清單、真實語音或本機連線權杖。'
  /usr/bin/open -R "$REPORT" >/dev/null 2>&1 || true
}
trap finish EXIT
trap 'exit 130' INT TERM
say() { printf '%s\n' "$*" | /usr/bin/tee -a "$REPORT"; }
field() { /usr/bin/plutil -extract "$1" raw -o - "$2" 2>/dev/null; }
say 'MarVoiReflex Mac compatibility probe 1'
say "macOS: $(/usr/bin/sw_vers -productVersion) ($( /usr/bin/sw_vers -buildVersion ))"
HW=x86_64
if [[ "$(/usr/sbin/sysctl -n hw.optional.arm64 2>/dev/null || echo 0)" == 1 ]]; then HW=arm64; fi
say "Hardware: $HW; shell: $(/usr/bin/uname -m)"
PACKAGE="$(/bin/cat "$ROOT/architecture.txt" 2>/dev/null || echo unknown)"
say "Package architecture: $PACKAGE"
say "Bundle minimum OS: $(/usr/libexec/PlistBuddy -c 'Print :LSMinimumSystemVersion' "$APP/Contents/Info.plist" 2>/dev/null || echo unspecified)"
say "Executable: $(/usr/bin/file -b "$EXE" 2>/dev/null || echo unavailable)"
say "Free disk MiB: $(/bin/df -k "$ROOT" | /usr/bin/awk 'NR==2{print int($4/1024)}')"
if /usr/bin/xattr -p com.apple.quarantine "$APP" >/dev/null 2>&1; then say 'App quarantine attribute: present'; else say 'App quarantine attribute: absent'; fi
if /usr/bin/codesign --verify --deep --strict "$APP" >"$TMP/sign.log" 2>&1; then
  say 'Code signature integrity: pass'
else
  say 'Code signature integrity: FAILED'
  redact <"$TMP/sign.log" >>"$REPORT"
  say 'Stop: re-extract the original verified release. No security settings changed.'
  exit 1
fi
if /usr/sbin/spctl --assess --type execute "$APP" >"$TMP/assessment.log" 2>&1; then
  say 'Gatekeeper assessment: accepted'
else
  say 'Gatekeeper assessment: not accepted (ad-hoc/unnotarized previews can show this)'
  redact <"$TMP/assessment.log" >>"$REPORT"
fi
if [[ "$PACKAGE" != "$HW" ]]; then
  say 'Stop: wrong native architecture or missing architecture.txt; use the correct complete ZIP.'
  exit 1
fi
if [[ -f "$ROOT/download_macos_preview_models.sh" ]] && /bin/bash "$ROOT/download_macos_preview_models.sh" --verify-only >"$TMP/models.log" 2>&1; then
  say 'Model SHA-256: pass'
else
  say 'Model SHA-256: missing/incomplete; run official installer to download with consent.'
  if [[ -f "$TMP/models.log" ]]; then redact <"$TMP/models.log" | /usr/bin/tail -n 12 >>"$REPORT"; fi
fi
ID="$(/usr/bin/uuidgen | /usr/bin/tr -d '-' | /usr/bin/tr '[:upper:]' '[:lower:]')"
[[ "$ID" =~ ^[0-9a-f]{32}$ ]] || exit 1
SESSION="$HOME/MVR-Presentation/session-$ID"
if [[ -e "$SESSION" || -L "$HOME/MVR-Presentation" ]]; then say 'Stop: isolated test location is not safe.'; exit 1; fi
say 'Starting isolated six-fixture presentation session (no private files).'
"$EXE" --presentation --no-browser --presentation-session-id "$ID" >"$TMP/boot.log" 2>&1 &
PID=$!
STATE="$SESSION/state/connection.json"
CONNECTED=0
for ((i=0;i<90;i++)); do
  if ! /bin/kill -0 "$PID" 2>/dev/null; then break; fi
  if [[ -f "$STATE" ]]; then
    FOUND_ORIGIN="$(field origin "$STATE" || true)"
    FOUND_KEY="$(field token "$STATE" || true)"
    FOUND_PID="$(field pid "$STATE" || true)"
    if [[ "$FOUND_PID" == "$PID" && "$FOUND_ORIGIN" =~ ^http://127\.0\.0\.1:[0-9]{1,5}$ && "$FOUND_KEY" =~ ^[a-zA-Z0-9_-]{20,128}$ ]]; then
      ORIGIN="$FOUND_ORIGIN"; KEY="$FOUND_KEY"
      if /usr/bin/curl -fsS --noproxy '*' --max-time 2 -H "X-MarVoi-Key: $KEY" "$ORIGIN/api/status" -o "$TMP/status.json" 2>/dev/null; then CONNECTED=1; break; fi
    fi
  fi
  /bin/sleep 1
done
if [[ "$CONNECTED" != 1 ]]; then
  say 'Local app startup: FAILED (process stopped or no authenticated loopback HTTP server)'
  if ! /bin/kill -0 "$PID" 2>/dev/null; then wait "$PID"; say "Process exit code: $?"; PID=''; fi
  redact <"$TMP/boot.log" | /usr/bin/tail -n 45 >>"$REPORT"
  exit 1
fi
say 'Local app startup and loopback HTTP: pass'
READY=0
for ((i=0;i<60;i++)); do
  if ! /bin/kill -0 "$PID" 2>/dev/null; then break; fi
  if /usr/bin/curl -fsS --noproxy '*' --max-time 3 -H "X-MarVoi-Key: $KEY" "$ORIGIN/api/status" -o "$TMP/status.json" 2>/dev/null; then
    if [[ "$(field ready "$TMP/status.json" || true)" == true ]]; then READY=1; break; fi
  fi
  /bin/sleep 1
done
if [[ "$READY" != 1 ]]; then
  say 'Runtime ready: FAILED'
  field error "$TMP/status.json" | redact >>"$REPORT" || true
  redact <"$TMP/boot.log" | /usr/bin/tail -n 45 >>"$REPORT"
  exit 1
fi
say 'Runtime ready: pass'
if /usr/bin/curl -fsS --noproxy '*' --max-time 10 -H "X-MarVoi-Key: $KEY" "$ORIGIN/?launch=$KEY" -o /dev/null 2>/dev/null; then say 'Local browser HTML: pass'; else say 'Local browser HTML: FAILED'; fi
# Only the synthetic car picture is searched. No raw JSON or connection token
# is copied into the report.
if /usr/bin/curl -fsS --noproxy '*' --max-time 60 -H "X-MarVoi-Key: $KEY" -H 'Content-Type: application/json' --data '{"mode":"task","text":"幫我找汽車的照片"}' "$ORIGIN/api/text" -o "$TMP/test.json" 2>/dev/null; then
  RESULT="$(field result.status "$TMP/test.json" || echo unknown)"
  say "Isolated image search: $RESULT"
  if [[ "$RESULT" == searched ]]; then
    if [[ "$(field result.selected.0 "$TMP/test.json" || true)" == IMG_4128.jpg ]]; then say 'Synthetic car retrieval: pass'; else say 'Synthetic car retrieval: no definite match'; fi
  else
    field result.text "$TMP/test.json" | redact >>"$REPORT" || true
  fi
else
  say 'Isolated image search request: FAILED'
fi
say 'Diagnostic finished; actual browser microphone and Finder permission prompts not tested.'
