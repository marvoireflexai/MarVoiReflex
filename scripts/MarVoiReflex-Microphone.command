#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
exec /bin/bash ./MarVoiReflex-Install.command --presentation
