#!/bin/sh
# Fails if a public aedr.codec or aedr.session function declares `needs`, or an aedr.registers one
# needs more than its own service. `caps: []` stops a package from providing services, not from
# asking its caller for them (docs/adr/0001).
# The compiler already refuses a public function that hides a private one's `needs`.
set -eu
cd "$(dirname "$0")/.."
check() {
  signatures=$(blood map --sig "pkg/$1")
  # `blood map` gives the whole name, such as `aedr.codec.Request.decode`.
  if ! printf '%s\n' "$signatures" | grep -qF "pub fn aedr.$1.$2("; then
    echo "purity: no signatures to check in pkg/$1" >&2
    exit 1
  fi
  if printf '%s\n' "$signatures" | grep 'needs {' | grep -v "$3"; then
    echo "purity: the functions above, in pkg/$1, declare needs they should not" >&2
    exit 1
  fi
}
check codec Request.decode '^$'
check session Session.submit '^$'
check registers answer 'needs { RegisterMap }'
echo "purity: ok"
