#!/bin/bash
# Kept for older instructions: same as `python3 setup.py`.
exec "$(command -v python3 || command -v python)" "$(dirname "$0")/setup.py" "$@"
