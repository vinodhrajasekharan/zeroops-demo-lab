#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PIN='6592accc6eef73e2d7c7339885386480cb49838f'
APP='src/grubify'
if [[ -d "$APP/.git" ]]; then
  [[ "$(git -C "$APP" rev-parse HEAD)" == "$PIN" ]] || { echo 'Existing source differs from pinned commit; stopping.'; exit 1; }
else
  mkdir -p src
  git clone https://github.com/dm-chelupati/grubify.git "$APP"
  git -C "$APP" checkout --detach "$PIN"
fi
if git -C "$APP" apply --reverse --check "$PWD/patches/grubify.patch" 2>/dev/null; then
  echo 'Runtime/health patch already applied.'
else
  git -C "$APP" apply --check "$PWD/patches/grubify.patch"
  git -C "$APP" apply "$PWD/patches/grubify.patch"
fi
printf 'bin/\nobj/\n.git/\n' > "$APP/GrubifyApi/.dockerignore"
printf 'node_modules/\nbuild/\n.git/\n.env*\n' > "$APP/grubify-frontend/.dockerignore"
