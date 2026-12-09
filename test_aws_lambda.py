"""Pruebas de lo que cambia al correr en AWS Lambda detrás de CloudFront."""

import unittest
from unittest.mock import patch

import httpx

import anti_bots
import limites_compartidos
import server


class _TablaFalsa:
    """Imita update_item de DynamoDB con ADD sobre un contador por llave."""

    def __init__(self, falla: bool = False):
        self.items: dict[str, dict] = {}
        self.falla = falla

    def update_item(self, **kw):
        if self.falla:
            raise RuntimeError("dynamodb caído")
        k = kw["Key"]["k"]["S"]
        item = self.items.setdefault(k, {"n": 0})
        item["n"] += int(kw["ExpressionAttributeValues"][":uno"]["N"])
        item.setdefault("expira", int(kw["ExpressionAttributeValues"][":expira"]["N"]))
        return {"Attributes": {"n": {"N": str(item["n"])}}}


class ContadorCompartidoTests(unittest.TestCase):
    def test_sin_tabla_no_cuenta_y_se_usa_la_memoria(self):
        with patch.object(limites_compartidos, "_TABLA", ""):
            self.assertIsNone(limites_compartidos.contar("x", 60))

    def test_ventana_fija_y_ttl(self):
        tabla = _TablaFalsa()
        with patch.object(limites_compartidos, "_TABLA", "t"), patch.object(limites_compartidos, "_cliente", tabla):
            self.assertEqual(limites_compartidos.contar("rl#chat#1.2.3.4", 60, ahora=120.5), 1)
            self.assertEqual(limites_compartidos.contar("rl#chat#1.2.3.4", 60, ahora=179.9), 2)
            # Nueva ventana de un minuto: el contador vuelve a 1.
            self.assertEqual(limites_compartidos.contar("rl#chat#1.2.3.4", 60, ahora=180.0), 1)
        self.assertIn("rl#chat#1.2.3.4#120", tabla.items)
        self.assertEqual(tabla.items["rl#chat#1.2.3.4#120"]["expira"], 120 + 60 + 300)

    def test_si_dynamodb_falla_no_tumba_el_chat(self):
        with patch.object(limites_compartidos, "_TABLA", "t"), patch.object(
            limites_compartidos, "_cliente", _TablaFalsa(falla=True)
        ):
            self.assertIsNone(limites_compartidos.contar("x", 60))

    def test_topes_del_servidor_usan_el_contador_compartido(self):
        tabla = _TablaFalsa()
        with patch.object(limites_compartidos, "_TABLA", "t"), patch.object(limites_compartidos, "_cliente", tabla):
            server.rate_tracker.clear()
            self.assertTrue(server._allow_request("203.0.113.7", "chat", 2))
            self.assertTrue(server._allow_request("203.0.113.7", "chat", 2))
            self.assertFalse(server._allow_request("203.0.113.7", "chat", 2))
            # No tocó el contador en memoria: el tope es el mismo para todas las copias.
            self.assertEqual(server.rate_tracker, {})
            with patch.object(server, "WEB_CHAT_QUOTA_LIMIT", 1):
                self.assertTrue(server._consume_web_chat_quota("203.0.113.8"))
                self.assertFalse(server._consume_web_chat_quota("203.0.113.8"))
            with patch.object(anti_bots, "TOPE_HORA", 1):
                self.assertTrue(anti_bots.hay_cupo_global())
                self.assertFalse(anti_bots.hay_cupo_global())


class RetoCompartidoTests(unittest.TestCase):
    def test_un_reto_no_se_reusa_en_otra_copia(self):
        import base64, hashlib, json
        r = anti_bots.emitir_reto()
        numero = next(n for n in range(anti_bots.MAX_NUMERO + 1)
                      if hashlib.sha256(f"{r['salt']}{n}".encode()).hexdigest() == r["reto"])
        cab = base64.b64encode(json.dumps({**r, "numero": numero}).encode()).decode()
        tabla = _TablaFalsa()
        with patch.object(limites_compartidos, "_TABLA", "t"), patch.object(limites_compartidos, "_cliente", tabla):
            self.assertEqual(anti_bots.verificar(cab), (True, "ok"))
            anti_bots._usados.clear()  # otra copia: su memoria no lo ha visto
            self.assertEqual(anti_bots.verificar(cab), (False, "repetido"))


class OrigenCloudFrontTests(unittest.IsolatedAsyncioTestCase):
    async def _get(self, path, headers=None):
        transport = httpx.ASGITransport(app=server.app)
        async with httpx.AsyncClient(transport=transport, base_url="http://api") as c:
            return await c.get(path, headers=headers or {})

    async def test_sin_secreto_configurado_todo_pasa(self):
        with patch.object(server, "ORIGEN_SECRETO", ""):
            r = await self._get("/api/presentacion/acceso?t=x")
        self.assertNotEqual(r.status_code, 403)

    async def test_con_secreto_solo_pasa_lo_que_viene_de_cloudfront(self):
        with patch.object(server, "ORIGEN_SECRETO", "s3cr3t0"):
            sin = await self._get("/api/presentacion/acceso?t=x")
            mal = await self._get("/api/presentacion/acceso?t=x", {"x-origen-akaike": "otro"})
            bien = await self._get("/api/presentacion/acceso?t=x", {"x-origen-akaike": "s3cr3t0"})
            salud = await self._get("/api/health")
        self.assertEqual(sin.status_code, 403)
        self.assertEqual(mal.status_code, 403)
        self.assertNotEqual(bien.status_code, 403)
        self.assertEqual(salud.status_code, 200)

    def test_ip_del_visitante_solo_con_la_cabecera_de_cloudfront(self):
        from starlette.requests import Request

        def req(headers):
            return Request({"type": "http", "method": "GET", "path": "/", "query_string": b"",
                            "headers": [(k.encode(), v.encode()) for k, v in headers.items()],
                            "client": ("127.0.0.1", 1), "server": ("t", 80), "scheme": "http"})

        with patch.object(server, "ORIGEN_SECRETO", "s3cr3t0"):
            self.assertEqual(server._get_client_ip(req({"x-origen-akaike": "s3cr3t0", "x-ip-visitante": "206.62.142.48"})), "206.62.142.48")
            # Sin la cabecera secreta, la cabecera de IP no vale nada.
            self.assertEqual(server._get_client_ip(req({"x-ip-visitante": "206.62.142.48"})), "127.0.0.1")
            # Valor basura: se ignora.
            self.assertEqual(server._get_client_ip(req({"x-origen-akaike": "s3cr3t0", "x-ip-visitante": "x"})), "127.0.0.1")

    async def test_build_sha_de_aws(self):
        with patch.dict("os.environ", {"BUILD_SHA": "abc1234"}):
            r = await self._get("/api/health")
        self.assertEqual(r.json()["build_sha"], "abc1234")


if __name__ == "__main__":
    unittest.main()
