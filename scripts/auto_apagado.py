#!/usr/bin/env python3
"""Apaga este Codespace cuando lleva APAGADO_TRAS_MIN minutos sin actividad."""
import os
import time
import requests

IDLE_MIN = int(os.environ.get("APAGADO_TRAS_MIN", "15"))
ARCHIVO_ACTIVIDAD = "/tmp/picta_ultima_actividad"  # el bot lo actualiza al procesar mensajes
CARPETA_TRABAJO = os.environ.get("PICTA_SCRATCH_DIR", "/workspaces/picta_uploads")
NOMBRE = os.environ.get("CODESPACE_NAME", "")
TOKEN = os.environ.get("GH_CODESPACE_TOKEN", "")
ARRANQUE = time.time()


def ultima_actividad():
    marcas = [ARRANQUE]
    if os.path.exists(ARCHIVO_ACTIVIDAD):
        marcas.append(os.path.getmtime(ARCHIVO_ACTIVIDAD))
    if os.path.isdir(CARPETA_TRABAJO):  # descargas o subidas en curso
        for raiz, _, archivos in os.walk(CARPETA_TRABAJO):
            for f in archivos:
                try:
                    marcas.append(os.path.getmtime(os.path.join(raiz, f)))
                except OSError:
                    pass
    return max(marcas)


def apagar():
    r = requests.post(
        f"https://api.github.com/user/codespaces/{NOMBRE}/stop",
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
        timeout=30,
    )
    print("stop:", r.status_code, flush=True)


while True:
    time.sleep(60)
    if time.time() - ultima_actividad() > IDLE_MIN * 60:
        print("Inactivo, apagando", flush=True)
        apagar()
        break
