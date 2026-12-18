#!/usr/bin/env bash
# NSTECH | OPENTECH - Gestão de Notas Escrituradas (Linux/macOS)
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  echo "Criando ambiente virtual..."
  python3 -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
else
  source .venv/bin/activate
fi
python run.py "$@"
