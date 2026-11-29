#!/bin/bash
# Fixed upstream revisions and hashes, same weights as Windows v0.4.2.
set -euo pipefail
umask 077
ROOT="$(cd "$(dirname "$0")" && pwd -P)"
cd "$ROOT"
MODE="$1"
case "$MODE" in --verify-only|--download) ;; *) echo "Use --verify-only or --download." >&2; exit 2;; esac
fetch() {
  local file="$1" url="$2" expected="$3" actual
  if [[ -f "$file" ]]; then
    actual="$(/usr/bin/shasum -a 256 "$file" | /usr/bin/awk '{print $1}')"
    if [[ "$actual" == "$expected" ]]; then return 0; fi
  fi
  if [[ "$MODE" == --verify-only ]]; then return 1; fi
  /bin/mkdir -p "$(dirname "$file")"
  echo "Downloading $file"
  /usr/bin/curl --fail --location --retry 2 --connect-timeout 30 --proto '=https' --proto-redir '=https' --output "$file.part" "$url"
  actual="$(/usr/bin/shasum -a 256 "$file.part" | /usr/bin/awk '{print $1}')"
  [[ "$actual" == "$expected" ]] || { echo "SHA-256 mismatch: $file" >&2; exit 1; }
  /bin/mv -f "$file.part" "$file"
}
SENSE='https://huggingface.co/csukuangfj/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17/resolve/2365baeacb507f821a0c8120fcee3d484dba7a07'
BREEZE='https://huggingface.co/MediaTek-Research/Breeze2-VITS-onnx/resolve/4592eb1dc4222707c7a6482d3df4bc263c441041'
VISION='https://huggingface.co/onnx-community/siglip2-base-patch16-224-ONNX/resolve/ba1f3b0843f24bc5417d38e19c37b287d719b2f4'
fetch 'assets/asr/sensevoice-small/model.int8.onnx' "$SENSE/model.int8.onnx" c71f0ce00bec95b07744e116345e33d8cbbe08cef896382cf907bf4b51a2cd51
fetch 'assets/asr/sensevoice-small/tokens.txt' "$SENSE/tokens.txt" f449eb28dc567533d7fa59be34e2abca8784f771850c78a47fb731a31429a1dc
fetch 'assets/asr/sensevoice-small/LICENSE' "$SENSE/LICENSE" 221c6df10b0931a5629adad671ea48fb7747e034c414b6d2bfa275bc3dd4ea17
fetch 'assets/tts/breeze2/breeze2-vits.onnx' "$BREEZE/breeze2-vits.onnx" 13c5d190f911e8ab78db460749b5216663ea0b9497d4d4a2f35800b86fa4d6cf
fetch 'assets/tts/breeze2/lexicon.txt' "$BREEZE/lexicon.txt" fee63cb838fd0fb295292df8e42fcf5470204b4ced1f4fea8a9a01ef6cc1255e
fetch 'assets/tts/breeze2/tokens.txt' "$BREEZE/tokens.txt" 34b035b9aeb070df6188b022f29c00e0e142c7ade9f25611ced65db5e9cc8402
fetch 'assets/tts/breeze2/README.md' "$BREEZE/README.md" d7140754c9f4c08a2eb4995856b181584a7e7ffc1760a3890e1c5e61814c7cf8
fetch 'assets/vision/siglip2/onnx/text_model_int8.onnx' "$VISION/onnx/text_model_int8.onnx" 3a0603d3a00c05a80a6ded4743c16aaac7b1e62cdcc7e362e7ce418659b96400
fetch 'assets/vision/siglip2/onnx/vision_model_int8.onnx' "$VISION/onnx/vision_model_int8.onnx" 0dd31785a2713f1113ef2272472165c69d580473dae38d7b47568ac587795e70
fetch 'assets/vision/siglip2/tokenizer.json' "$VISION/tokenizer.json" cb9140fae3ac5122c972d37adf83e1248471a38147ad76f8215c8872c6fd8322
echo 'All local model files passed SHA-256 verification.'
