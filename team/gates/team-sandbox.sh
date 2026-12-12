#!/usr/bin/env bash
set -euo pipefail
mise exec -- mix compile --warnings-as-errors --force
mise exec -- mix format --check-formatted
mise exec -- mix test
