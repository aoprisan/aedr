#!/bin/sh
# Fails if a public aedr.codec or aedr.session function declares `needs`. `caps: []` stops a package
# from providing services, not from asking its caller for them (docs/adr/0001).
# The compiler already refuses a public function that hides a private one's `needs`.
set -eu
cd "$(dirname "$0")/.."
check() {
  signatures=$(blood map --sig "pkg/$1")
  case "$signatures" in
    *"pub fn $2("*) ;;
    *) echo "purity: no signatures to check in pkg/$1" >&2; exit 1 ;;
  esac
  if printf '%s\n' "$signatures" | grep 'needs {'; then
    echo "purity: the functions above, in pkg/$1, declare needs" >&2
    exit 1
  fi
}
check codec Request.decode
check session Session.submit
echo "purity: ok"
