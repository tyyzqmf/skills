#!/usr/bin/env bash
# One-time (idempotent) setup for the brand skill: a Python venv with the toolkit's
# dependencies, the brand fonts in the user's font folder (PPTX and LibreOffice find fonts by name,
# so Inter Display Medium and Noto Sans SC Medium must be installed), plus a check for Chromium.
# Prints the Python to use on its last line.
#   bash <this skill's folder>/setup.sh
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="${MQ_VENV:-$HOME/.local/share/mingfeiq-brand/venv}"
REQ="$DIR/requirements.txt"
STAMP="$VENV/.mq-requirements"

if [[ ! -x "$VENV/bin/python" ]]; then
  python3 -m venv "$VENV" || { echo "setup: python3 -m venv failed; install python3-venv first" >&2; exit 1; }
fi
if ! cmp -s "$REQ" "$STAMP"; then
  "$VENV/bin/pip" install --quiet --upgrade pip
  "$VENV/bin/pip" install --quiet -r "$REQ"
  cp "$REQ" "$STAMP"
fi
# Fonts: the shipped TTFs, and Noto Sans SC Regular/Medium/Bold from notofonts/noto-cjk with its OFL, checked by sha256.
if [[ "$(uname)" == Darwin ]]; then FONTDIR="$HOME/Library/Fonts"; else FONTDIR="${XDG_DATA_HOME:-$HOME/.local/share}/fonts/mingfeiq"; fi
mkdir -p "$FONTDIR"
fresh=0
for f in "$DIR"/fonts/Inter*.ttf "$DIR"/fonts/JetBrainsMono-*.ttf; do
  cmp -s "$f" "$FONTDIR/$(basename "$f")" || { cp "$f" "$FONTDIR/"; fresh=1; }
done
NOTO="https://raw.githubusercontent.com/notofonts/noto-cjk/Sans2.004"
sha() { if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }
while read -r src name sum; do
  [[ -f "$FONTDIR/$name" && "$(sha "$FONTDIR/$name")" == "$sum" ]] && continue
  tmp="$(mktemp)"
  curl -sSfL --retry 2 -o "$tmp" "$NOTO/$src" || { rm -f "$tmp"; echo "setup: could not download $NOTO/$src" >&2; exit 1; }
  [[ "$(sha "$tmp")" == "$sum" ]] || { rm -f "$tmp"; echo "setup: $name does not match its sha256; not installed" >&2; exit 1; }
  mv "$tmp" "$FONTDIR/$name"; chmod 644 "$FONTDIR/$name"; fresh=1
done <<'SUMS'
Sans/SubsetOTF/SC/NotoSansSC-Regular.otf NotoSansSC-Regular.otf faa6c9df652116dde789d351359f3d7e5d2285a2b2a1f04a2d7244df706d5ea9
Sans/SubsetOTF/SC/NotoSansSC-Medium.otf NotoSansSC-Medium.otf 7633f5a016d4dd95e685a69633d818aabc4644c4b08e26bd35b1b30c45ed5dda
Sans/SubsetOTF/SC/NotoSansSC-Bold.otf NotoSansSC-Bold.otf c6cb5a93abaa9edc8ee7463b7ebb7f42d618d40e6ed2f7a5371c97b0b64767c0
LICENSE OFL-NotoSansSC.txt 6a73f9541c2de74158c0e7cf6b0a58ef774f5a780bf191f2d7ec9cc53efe2bf2
SUMS
if [[ $fresh == 1 ]] && command -v fc-cache >/dev/null; then fc-cache -f "$FONTDIR" >/dev/null; fi
if ! command -v chromium >/dev/null && ! command -v chromium-browser >/dev/null && ! command -v google-chrome >/dev/null; then
  echo "setup: Chromium or Google Chrome is needed for HTML/PDF and chart images; install one and rerun" >&2
  exit 1
fi
command -v soffice >/dev/null || echo "setup: note: LibreOffice (soffice) is not installed; PPT pages can't be previewed as images" >&2
echo "$VENV/bin/python"
