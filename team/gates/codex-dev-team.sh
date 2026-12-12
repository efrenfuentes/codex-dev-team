#!/usr/bin/env bash
set -euo pipefail
bash -n install.sh
python3 -B -m unittest discover -s team/tests -v
