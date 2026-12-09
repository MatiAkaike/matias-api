# matias-api en AWS (desde el 9-dic-2026)

La API pública de MATIAS (chat de akaike.lat, analítica, presentación, asistente de las
ofertas) corre en **AWS Lambda** detrás del CloudFront de www.akaike.lat. Antes estaba en
Render (plan gratuito: se dormía y tardaba 30–60 s en despertar).

```
navegador ──► www.akaike.lat/api/*  (CloudFront E1LHQOVSC4KHAM)
                 │  función akaike-matias-api-ip: pone la IP real en x-ip-visitante
                 │  cabecera secreta x-origen-akaike (Parameter Store)
                 ▼
              Lambda akaike-matias-web-api (arm64, Python 3.13, Lambda Web Adapter + uvicorn)
                 ├─ Parameter Store /akaike/matias-web-api/*  (DeepSeek, Supabase, token admin)
                 ├─ DynamoDB akaike-matias-web-limites         (topes por IP, cuota, reto usado)
                 └─ Supabase Postgres                           (conversaciones, leads, analítica)
```

## Desplegar

Un push a `main` **ya no publica** en producción. Después del push:

```bash
aws/desplegar.sh            # HEAD; o aws/desplegar.sh <commit>
```

Empaqueta solo lo del commit (`git archive`), sube el código, deja la configuración y
comprueba que `/api/health` devuelva ese commit. Volver atrás: `aws/desplegar.sh <commit-anterior>`.

## Secretos

`aws/cargar_parametros.py --ruta /akaike/matias-web-api/ <archivos .env>` los sube como
SecureString sin mostrarlos. La Lambda los lee al arrancar (`aws/arranque.py`). Nada de
secretos en el repo ni en la configuración de la función.

## CloudFront

`aws/cloudfront_api.py --distribucion E1LHQOVSC4KHAM --a lambda|render` mueve la ruta
`/api/*` entre la Lambda y Render. Con `render` se vuelve atrás en un par de minutos
(mientras el servicio de Render exista).

## Diferencias con Render

- Varias copias del proceso a la vez: los topes y el «reto ya usado» van a DynamoDB
  (`limites_compartidos.py`); sin `LIMITES_TABLA` se usa la memoria, como en Render.
- Lambda congela el proceso al responder: las alertas de abuso se esperan, no quedan sueltas.
- La URL de Lambda no conserva `X-Forwarded-For`: la IP real llega en `x-ip-visitante`, y la
  API solo la cree si viene con la cabecera secreta de CloudFront.
- Un ping cada 5 minutos (EventBridge Scheduler) mantiene una copia despierta.
- Tope de 20 copias simultáneas (acota el costo ante un abuso).

Costo esperado: menos de 3 US$ al mes (Lambda, DynamoDB por demanda, logs 30 días).
