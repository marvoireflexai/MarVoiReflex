#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
exec /bin/bash ./MarVoiReflex-ARM64-Start.command --presentation
