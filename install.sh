#!/usr/bin/env bash
set -euo pipefail
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 não encontrado no sistema."
  exit 1
fi

if [ ! -d "$PROJECT_DIR/venv" ]; then
  echo "Criando virtualenv..."
  python3 -m venv "$PROJECT_DIR/venv"
fi

source "$PROJECT_DIR/venv/bin/activate"
python -m pip install --upgrade pip
python -m pip install -r "$PROJECT_DIR/requirements.txt"
"$PROJECT_DIR/scripts/install_desktop.sh"

echo
echo "Instalação concluída."
echo "Você já pode abrir o app pelo menu, pela área de trabalho ou com:"
echo "  $HOME/.local/bin/visualizador-pes"
