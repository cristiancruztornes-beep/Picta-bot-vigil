#!/usr/bin/env bash
# Se ejecuta cada vez que el Codespace arranca (postStartCommand).
set -e
cd "$(dirname "$0")/.."

mkdir -p "$PICTA_SCRATCH_DIR"
[ -d node_modules ] || npm install

# Quita cualquier webhook viejo: sin esto el bot no recibe mensajes por polling
curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/deleteWebhook" > /dev/null || true

pkill -f "start.mjs" 2>/dev/null || true
pkill -f "server.js" 2>/dev/null || true
pkill -f "auto_apagado.py" 2>/dev/null || true
nohup node server.js > /tmp/picta.log 2>&1 &
nohup python3 scripts/auto_apagado.py > /tmp/apagado.log 2>&1 &

sleep 10
if [ ! -f /tmp/aviso_listo ]; then
  curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
    -d "chat_id=${TELEGRAM_OWNER_ID}" \
    -d "text=✅ Bot listo en el Codespace" > /dev/null || true
  touch /tmp/aviso_listo
fi
