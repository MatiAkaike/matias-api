"""Arranque de la API en AWS Lambda (con Lambda Web Adapter).

1. Lee los secretos de Parameter Store (ruta ``PARAMETROS_SSM``) y los pone en el
   entorno, sin pisar lo que ya venga configurado en la Lambda. Así ningún secreto
   queda en la configuración de la función.
2. Levanta uvicorn en 127.0.0.1:8080, el puerto al que el adaptador manda cada
   solicitud. Sin ``proxy_headers``: la IP del visitante la resuelve
   ``server._get_client_ip`` con X-Forwarded-For, igual que en Render.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))


def cargar_parametros() -> int:
    ruta = os.getenv("PARAMETROS_SSM", "").strip()
    if not ruta:
        return 0
    import boto3  # viene con el runtime de Python de Lambda

    ssm = boto3.client("ssm")
    cargados = 0
    for pagina in ssm.get_paginator("get_parameters_by_path").paginate(
        Path=ruta, WithDecryption=True, Recursive=False
    ):
        for p in pagina["Parameters"]:
            nombre = p["Name"].rsplit("/", 1)[-1]
            if nombre not in os.environ:
                os.environ[nombre] = p["Value"]
                cargados += 1
    return cargados


if __name__ == "__main__":
    n = cargar_parametros()
    print(f"arranque: {n} parámetros cargados de Parameter Store", flush=True)
    os.chdir(RAIZ)
    import uvicorn

    uvicorn.run(
        "server:app",
        host="127.0.0.1",
        port=int(os.getenv("AWS_LWA_PORT", "8080")),
        proxy_headers=False,
        access_log=False,
        log_level="info",
    )
