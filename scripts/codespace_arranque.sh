
#!/usr/bin/env bash
# Se ejecuta cada vez que el Codespace arranca (postAttachCommand).
set -e
cd "$(dirname "$0")/.."

mkdir -p "$PICTA_SCRATCH_DIR"
[ -d node_modules ] || npm install
[ -f dist/index.html ] || npx vite build

# Entorno virtual propio: evita el error "externally-managed-environment"
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q -r telethon/requirements.txt requests

# Telethon y el bot usan este Python
export PYTHON_BIN="$PWD/.venv/bin/python"

pkill -f "start.mjs" 2>/dev/null || true
pkill -f "auto_apagado.py" 2>/dev/null || true
curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/deleteWebhook" > /dev/null || true
nohup node start.mjs > /tmp/picta.log 2>&1 &
nohup .venv/bin/python scripts/auto_apagado.py > /tmp/apagado.log 2>&1 &

sleep 10
curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
  -d "chat_id=${TELEGRAM_OWNER_ID}" \
  -d "text=✅ Bot listo en el Codespace" > /dev/null || true