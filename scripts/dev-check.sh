#!/usr/bin/env bash
set -euo pipefail
ruff check --fix .
black .
pytest -q
