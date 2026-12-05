#!/usr/bin/env python3
"""
Descargador MTProto con Telethon, llamado desde el bot (Node.js).

Salida por stdout (una línea por evento):
  PROGRESO <bytes_descargados> <bytes_totales>
  OK <ruta_archivo>
  ERROR <mensaje>

Uso:
  python3 telethon/descargar_telethon.py --chat -1001234567890 --msg 456 --salida ruta.mp4

Requiere sesion_telethon.session (copiada desde tu PC, ya autorizada).
Nunca pide login en el servidor: si la sesión no está autorizada, sale con ERROR.
"""
import argparse
import asyncio
import os
import random
import sys
from pathlib import Path

from telethon import TelegramClient
from telethon.errors import FloodWaitError


def emitir(linea):
    print(linea, flush=True)


def cargar_env(ruta=".env"):
    p = Path(ruta)
    if not p.exists():
        return
    for linea in p.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        os.environ.setdefault(clave.strip(), valor.strip())


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chat", required=True)
    ap.add_argument("--msg", required=True, type=int)
    ap.add_argument("--salida", required=True)
    ap.add_argument("--intentos", type=int, default=20)
    args = ap.parse_args()

    cargar_env()
    try:
        api_id = int(os.environ["TELEGRAM_API_ID"])
        api_hash = os.environ["TELEGRAM_API_HASH"]
    except KeyError as e:
        emitir(f"ERROR falta la variable {e}")
        return 2

    chat = int(args.chat) if args.chat.lstrip("-").isdigit() else args.chat
    client = TelegramClient(
        "sesion_telethon",
        api_id,
        api_hash,
        request_retries=5,
        retry_delay=2,
        connection_retries=10,
        flood_sleep_threshold=120,
    )
    await client.connect()
    if not await client.is_user_authorized():
        emitir("ERROR sesion_telethon no autorizada: copia el .session desde tu PC")
        await client.disconnect()
        return 3

    # Carga los chats de la cuenta para que Telethon encuentre el peer
    await client.get_dialogs(limit=200)

    msg = await client.get_messages(chat, ids=args.msg)
    if not msg or not msg.media:
        emitir("ERROR no se encontró el mensaje o no tiene archivo")
        await client.disconnect()
        return 4

    total = msg.file.size or 0
    salida = Path(args.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)

    def progreso(actual, _total):
        emitir(f"PROGRESO {actual} {total}")

    ok = False
    ultimo_error = ""
    for intento in range(1, args.intentos + 1):
        try:
            await client.download_media(msg, file=str(salida), progress_callback=progreso)
            ok = True
            break
        except FloodWaitError as e:
            espera = e.seconds + 1
            emitir(f"INFO FloodWait {espera}s")
            await asyncio.sleep(espera)
        except Exception as e:
            ultimo_error = f"{type(e).__name__}: {e}"
            espera = min(30, 2 ** min(intento, 5)) + random.random()
            emitir(f"INFO intento {intento}/{args.intentos} falló ({ultimo_error}); reintento en {espera:.0f}s")
            await asyncio.sleep(espera)

    await client.disconnect()
    if ok:
        emitir(f"OK {salida}")
        return 0
    emitir(f"ERROR tras {args.intentos} intentos: {ultimo_error}")
    return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
