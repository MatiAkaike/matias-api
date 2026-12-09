"""Carga los secretos de la API en Parameter Store (SecureString), sin mostrarlos.

Uso:
    python aws/cargar_parametros.py --ruta /akaike/matias-web-api/ ARCHIVO.env [ARCHIVO.env ...]

Toma cada variable de ``SECRETOS`` del primer archivo .env que la tenga (en el
orden dado). ``ORIGEN_SECRETO`` (la cabecera que pone CloudFront) se genera al azar
solo si todavía no existe. Imprime nombres y huellas cortas, nunca valores.
"""

from __future__ import annotations

import argparse
import hashlib
import secrets

import boto3
from dotenv import dotenv_values

SECRETOS = (
    "DEEPSEEK_API_KEY",
    "SUPABASE_HOST",
    "SUPABASE_USER",
    "SUPABASE_PASSWORD",
    "SUPABASE_PORT",
    "SUPABASE_DB",
    "MATIAS_ADMIN_TOKEN",
)


def huella(v: str) -> str:
    return hashlib.sha256(v.encode()).hexdigest()[:8]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ruta", required=True)
    ap.add_argument("archivos", nargs="+")
    a = ap.parse_args()
    ruta = a.ruta if a.ruta.endswith("/") else a.ruta + "/"
    fuentes = [dotenv_values(f) for f in a.archivos]
    ssm = boto3.client("ssm")

    for nombre in SECRETOS:
        valor = next((f[nombre] for f in fuentes if f.get(nombre)), None)
        if not valor:
            print(f"FALTA {nombre}")
            continue
        ssm.put_parameter(Name=ruta + nombre, Value=valor, Type="SecureString", Overwrite=True)
        print(f"ok {nombre} ({huella(valor)})")

    try:
        actual = ssm.get_parameter(Name=ruta + "ORIGEN_SECRETO", WithDecryption=True)["Parameter"]["Value"]
        print(f"ya existe ORIGEN_SECRETO ({huella(actual)})")
    except ssm.exceptions.ParameterNotFound:
        nuevo = secrets.token_urlsafe(32)
        ssm.put_parameter(Name=ruta + "ORIGEN_SECRETO", Value=nuevo, Type="SecureString")
        print(f"creado ORIGEN_SECRETO ({huella(nuevo)})")


if __name__ == "__main__":
    main()
