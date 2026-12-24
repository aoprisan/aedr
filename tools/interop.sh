#!/bin/sh
# Tests aedr's client and server against pymodbus. Needs Python 3.11 or newer, and the network once
# to fetch pymodbus. Everything it creates is under .interop/. Usage: tools/interop.sh [SEED]
set -eu
cd "$(dirname "$0")/.."
[ -x .interop/venv/bin/python ] || python3 -m venv .interop/venv
.interop/venv/bin/python -m pip install --quiet --disable-pip-version-check --require-hashes -r interop/requirements.txt
blood build aedr.interop.main -o .interop/interop
exec .interop/venv/bin/python interop/check.py .interop/interop "$@"
