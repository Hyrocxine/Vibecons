#!/bin/sh
set -eu
if [ "$#" = 0 ]; then set -- install; fi
exec python3 "$(dirname "$0")/manage.py" "$@"
