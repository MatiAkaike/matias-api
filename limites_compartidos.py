"""Contadores compartidos para los topes de uso cuando la API corre en AWS Lambda.

En Render había un solo proceso y los topes (por IP y minuto, la cuota diaria del
chat y el tope global por hora) vivían en memoria. En Lambda puede haber varias
copias del proceso a la vez, y cada una tendría sus propios contadores: un abuso
repartido entre copias multiplicaría los topes. Por eso, si ``LIMITES_TABLA`` está
configurada, los contadores viven en una tabla de DynamoDB con ventanas fijas y
borrado automático por TTL.

Sin ``LIMITES_TABLA`` (Render, local, pruebas) ``contar`` devuelve ``None`` y el
llamador usa su contador en memoria de siempre. Si DynamoDB falla, también
devuelve ``None``: un problema del contador nunca tumba el chat.

Tabla: llave de partición ``k`` (texto) y atributo TTL ``expira``.
"""

from __future__ import annotations

import os
import time

_TABLA = os.getenv("LIMITES_TABLA", "").strip()
_cliente = None


def activo() -> bool:
    return bool(_TABLA)


def _dynamodb():
    global _cliente
    if _cliente is None:
        import boto3  # incluido en el runtime de Lambda; solo se importa si hay tabla

        _cliente = boto3.client("dynamodb")
    return _cliente


def contar(clave: str, ventana_s: int, ahora: float | None = None) -> int | None:
    """Suma 1 al contador de ``clave`` en la ventana fija actual y devuelve el total.

    Devuelve ``None`` si no hay tabla configurada o si DynamoDB falla.
    """
    if not _TABLA:
        return None
    ahora = time.time() if ahora is None else ahora
    inicio = int(ahora // ventana_s) * ventana_s
    try:
        resp = _dynamodb().update_item(
            TableName=_TABLA,
            Key={"k": {"S": f"{clave}#{inicio}"}},
            UpdateExpression="ADD n :uno SET expira = if_not_exists(expira, :expira)",
            ExpressionAttributeValues={
                ":uno": {"N": "1"},
                ":expira": {"N": str(inicio + ventana_s + 300)},
            },
            ReturnValues="UPDATED_NEW",
        )
        return int(resp["Attributes"]["n"]["N"])
    except Exception as exc:  # nunca tumbar el chat por el contador
        print(f"WARNING: contador compartido no disponible ({type(exc).__name__})")
        return None
