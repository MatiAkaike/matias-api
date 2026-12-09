"""Apunta la ruta /api/* de www.akaike.lat (CloudFront) a la Lambda o de vuelta a Render.

Uso:
    python aws/cloudfront_api.py --distribucion ID --a lambda   # pasa a AWS
    python aws/cloudfront_api.py --distribucion ID --a render   # vuelta atrás inmediata

Con ``--a lambda`` crea (o actualiza) el origen ``aws-matias-api`` con la URL de la
función y la cabecera secreta ``x-origen-akaike`` leída de Parameter Store. El
origen de Render no se borra: queda para volver atrás en un minuto.
No imprime el secreto.
"""

from __future__ import annotations

import argparse
import copy

import boto3

FUNCION = "akaike-matias-web-api"
PARAMETRO = "/akaike/matias-web-api/ORIGEN_SECRETO"
ORIGEN_LAMBDA = "aws-matias-api"
ORIGEN_RENDER = "render-matias-api"
RUTA = "/api/*"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--distribucion", required=True)
    ap.add_argument("--a", choices=("lambda", "render"), required=True)
    a = ap.parse_args()

    cf = boto3.client("cloudfront")
    r = cf.get_distribution_config(Id=a.distribucion)
    cfg, etag = r["DistributionConfig"], r["ETag"]
    origenes = cfg["Origins"]["Items"]
    destino = ORIGEN_RENDER

    if a.a == "lambda":
        url = boto3.client("lambda").get_function_url_config(FunctionName=FUNCION)["FunctionUrl"]
        dominio = url.split("://", 1)[1].rstrip("/")
        secreto = boto3.client("ssm").get_parameter(Name=PARAMETRO, WithDecryption=True)["Parameter"]["Value"]
        base = next(o for o in origenes if o["Id"] == ORIGEN_RENDER)
        nuevo = copy.deepcopy(base)
        nuevo.update(
            Id=ORIGEN_LAMBDA,
            DomainName=dominio,
            CustomHeaders={"Quantity": 1, "Items": [{"HeaderName": "x-origen-akaike", "HeaderValue": secreto}]},
        )
        nuevo["CustomOriginConfig"]["OriginReadTimeout"] = 60
        origenes[:] = [o for o in origenes if o["Id"] != ORIGEN_LAMBDA] + [nuevo]
        cfg["Origins"]["Quantity"] = len(origenes)
        destino = ORIGEN_LAMBDA

    cambiadas = 0
    for b in cfg["CacheBehaviors"].get("Items", []):
        if b["PathPattern"] == RUTA:
            b["TargetOriginId"] = destino
            cambiadas += 1
    if cambiadas != 1:
        raise SystemExit(f"esperaba una ruta {RUTA}, encontré {cambiadas}")

    cf.update_distribution(Id=a.distribucion, IfMatch=etag, DistributionConfig=cfg)
    print(f"{RUTA} -> {destino} (CloudFront tarda unos minutos en propagar)")


if __name__ == "__main__":
    main()
