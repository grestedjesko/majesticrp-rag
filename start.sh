#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
key="${OPENROUTER_API_KEY:-}"
unset OPENROUTER_API_KEY
if [[ -z "$key" && -f .env ]]; then
  key="$(sed -n 's/^OPENROUTER_API_KEY=//p' .env | head -n 1 | tr -d '\r')"
fi
if [[ ! -x .venv/bin/python ]]; then
  python3.11 -m venv .venv
fi
.venv/bin/python -m pip install -q -r backend/requirements-full.txt
(
  cd web
  if [[ ! -x node_modules/.bin/vite || package-lock.json -nt node_modules ]]; then
    npm ci --no-audit --no-fund
  fi
  npm run build
)
export HF_HUB_DOWNLOAD_TIMEOUT=120
echo 'Загружаю FRIDA и реранкер. При первом запуске нужно скачать около 3,76 ГБ.'
.venv/bin/python -m backend.download_models
export HF_HUB_OFFLINE=1
if [[ -z "$key" ]]; then
  read -rsp 'OpenRouter API key (ввод скрыт): ' key
  echo
  [[ -n "$key" ]] || { echo 'Нужен непустой ключ'; exit 1; }
fi
export OPENROUTER_API_KEY="$key"
echo 'После Application startup complete открой http://127.0.0.1:8000'
exec .venv/bin/python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
