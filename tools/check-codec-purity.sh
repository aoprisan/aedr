#!/bin/sh
# Fails if a public aedr.codec function declares `needs`. `caps: []` stops the package from
# providing services, not from asking its caller for them (docs/adr/0001).
# The compiler already refuses a public function that hides a private one's `needs`.
set -eu
cd "$(dirname "$0")/.."
signatures=$(blood map --sig pkg/codec)
case "$signatures" in
  *"pub fn Request.decode("*) ;;
  *) echo "codec purity: no signatures to check" >&2; exit 1 ;;
esac
if printf '%s\n' "$signatures" | grep 'needs {'; then
  echo "codec purity: the functions above declare needs" >&2
  exit 1
fi
echo "codec purity: ok"
