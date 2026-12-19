#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
setup/init-dev-ubuntu.sh
exec make PYTHON=.venv/bin/python test prefix-test "$@"
