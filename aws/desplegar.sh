#!/usr/bin/env bash
# =============================================================================
# Despliegue de matias-api en AWS Lambda (us-east-1, arm64, Python 3.13).
#
#   aws/desplegar.sh [commit]      # por omisión, HEAD
#
# - Empaqueta SOLO los archivos del commit (git archive): nada local ni .env.
# - Dependencias para Linux arm64 / CPython 3.13 (pip --platform), sin Docker.
# - Crea lo que falte (rol, tabla de topes, logs, función, URL, ping cada 5 min)
#   y actualiza el código. Es idempotente: se puede correr las veces que haga falta.
# - Los secretos NO pasan por aquí: viven en Parameter Store (aws/cargar_parametros.py)
#   y la Lambda los lee al arrancar (aws/arranque.py).
#
# Variables: AWS_PROFILE (por omisión matias-signals-dev-source), PYTHON_BIN.
# Vuelta atrás: aws/desplegar.sh <commit-anterior>, o quitar la ruta /api/* de
# CloudFront hacia esta Lambda y devolverla al origen de Render (docs/AWS.md).
# =============================================================================
set -euo pipefail

export AWS_PROFILE="${AWS_PROFILE:-matias-signals-dev-source}"
export AWS_REGION="${AWS_REGION:-us-east-1}"
export AWS_PAGER=""
PYTHON_BIN="${PYTHON_BIN:-python3}"

FUNCION="akaike-matias-web-api"
ROL="akaike-matias-web-api-rol"
TABLA="akaike-matias-web-limites"
PARAMETROS="/akaike/matias-web-api/"
PING="akaike-matias-web-api-despierta"
ROL_PING="akaike-matias-web-api-despierta-rol"
CAPA_LWA="arn:aws:lambda:us-east-1:753240598075:layer:LambdaAdapterLayerArm64:30"
CORS="https://www.akaike.lat,https://akaike.lat,https://matias-score.ai,https://www.matias-score.ai,http://localhost:5173"

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
COMMIT="$(git -C "$RAIZ" rev-parse "${1:-HEAD}")"
CUENTA="$(aws sts get-caller-identity --query Account --output text)"
TRABAJO="$(mktemp -d "${TMPDIR:-/tmp}/matias-web-api.XXXXXX")"
trap 'rm -rf "$TRABAJO"' EXIT
log() { echo "[desplegar] $*"; }

# ── 1. Paquete ──────────────────────────────────────────────────────────────
log "commit ${COMMIT:0:12}"
mkdir -p "$TRABAJO/pkg"
git -C "$RAIZ" archive "$COMMIT" | tar -x -C "$TRABAJO/pkg"
(
  cd "$TRABAJO/pkg"
  rm -rf .git* ops scripts docs test_*.py conftest.py render.yaml start.sh aws/desplegar.sh aws/cargar_parametros.py aws/cloudfront_api.py
)
"$PYTHON_BIN" -m pip install -q --target "$TRABAJO/pkg" --platform manylinux2014_aarch64 \
  --implementation cp --python-version 3.13 --abi cp313 --only-binary=:all: \
  -r "$TRABAJO/pkg/requirements.txt"
find "$TRABAJO/pkg" -type d -name __pycache__ -prune -exec rm -rf {} +
chmod 755 "$TRABAJO/pkg/aws/run.sh"
(cd "$TRABAJO/pkg" && zip -q -r -X ../paquete.zip .)
log "paquete $(du -h "$TRABAJO/paquete.zip" | cut -f1)"

# ── 2. Rol de la Lambda ─────────────────────────────────────────────────────
if ! aws iam get-role --role-name "$ROL" >/dev/null 2>&1; then
  log "creando rol $ROL"
  aws iam create-role --role-name "$ROL" --assume-role-policy-document \
    '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}' \
    --tags Key=Project,Value=akaike-matias-web >/dev/null
  aws iam attach-role-policy --role-name "$ROL" \
    --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
  sleep 10  # el rol tarda en propagarse
fi
aws iam put-role-policy --role-name "$ROL" --policy-name acceso-minimo --policy-document "{
  \"Version\":\"2012-10-17\",\"Statement\":[
    {\"Effect\":\"Allow\",\"Action\":\"dynamodb:UpdateItem\",\"Resource\":\"arn:aws:dynamodb:${AWS_REGION}:${CUENTA}:table/${TABLA}\"},
    {\"Effect\":\"Allow\",\"Action\":\"ssm:GetParametersByPath\",\"Resource\":[\"arn:aws:ssm:${AWS_REGION}:${CUENTA}:parameter${PARAMETROS%/}\",\"arn:aws:ssm:${AWS_REGION}:${CUENTA}:parameter${PARAMETROS}*\"]}]}"

# ── 3. Tabla de topes compartidos ───────────────────────────────────────────
if ! aws dynamodb describe-table --table-name "$TABLA" >/dev/null 2>&1; then
  log "creando tabla $TABLA"
  aws dynamodb create-table --table-name "$TABLA" --billing-mode PAY_PER_REQUEST \
    --attribute-definitions AttributeName=k,AttributeType=S --key-schema AttributeName=k,KeyType=HASH \
    --tags Key=Project,Value=akaike-matias-web >/dev/null
  aws dynamodb wait table-exists --table-name "$TABLA"
  aws dynamodb update-time-to-live --table-name "$TABLA" \
    --time-to-live-specification Enabled=true,AttributeName=expira >/dev/null
fi

# ── 4. Logs (30 días) ───────────────────────────────────────────────────────
aws logs create-log-group --log-group-name "/aws/lambda/$FUNCION" 2>/dev/null || true
aws logs put-retention-policy --log-group-name "/aws/lambda/$FUNCION" --retention-in-days 30

# ── 5. Función ──────────────────────────────────────────────────────────────
ENTORNO="Variables={AWS_LAMBDA_EXEC_WRAPPER=/opt/bootstrap,AWS_LWA_PORT=8080,AWS_LWA_READINESS_CHECK_PATH=/api/health,PARAMETROS_SSM=${PARAMETROS},LIMITES_TABLA=${TABLA},SQLITE_PATH=/tmp/matias_chat.db,HOME=/tmp,PYTHONUNBUFFERED=1,BUILD_SHA=${COMMIT},CORS_ORIGINS=\"${CORS}\"}"
if ! aws lambda get-function --function-name "$FUNCION" >/dev/null 2>&1; then
  log "creando función $FUNCION"
  aws lambda create-function --function-name "$FUNCION" --runtime python3.13 --architectures arm64 \
    --role "arn:aws:iam::${CUENTA}:role/${ROL}" --handler aws/run.sh --memory-size 1024 --timeout 60 \
    --layers "$CAPA_LWA" --environment "$ENTORNO" --zip-file "fileb://$TRABAJO/paquete.zip" \
    --tags Project=akaike-matias-web >/dev/null
  aws lambda wait function-active-v2 --function-name "$FUNCION"
else
  aws lambda update-function-code --function-name "$FUNCION" --zip-file "fileb://$TRABAJO/paquete.zip" >/dev/null
  aws lambda wait function-updated-v2 --function-name "$FUNCION"
  aws lambda update-function-configuration --function-name "$FUNCION" --handler aws/run.sh \
    --runtime python3.13 --memory-size 1024 --timeout 60 --layers "$CAPA_LWA" --environment "$ENTORNO" >/dev/null
  aws lambda wait function-updated-v2 --function-name "$FUNCION"
fi

# Tope de copias simultáneas: acota el costo ante un abuso (el chat real usa 1–3).
aws lambda put-function-concurrency --function-name "$FUNCION" --reserved-concurrent-executions 20 >/dev/null

# ── 6. URL de la función (la protege la cabecera secreta de CloudFront) ─────
if ! aws lambda get-function-url-config --function-name "$FUNCION" >/dev/null 2>&1; then
  aws lambda create-function-url-config --function-name "$FUNCION" --auth-type NONE >/dev/null
  aws lambda add-permission --function-name "$FUNCION" --statement-id url-publica \
    --action lambda:InvokeFunctionUrl --principal "*" --function-url-auth-type NONE >/dev/null
fi
# Desde oct-2025 la URL pública también necesita lambda:InvokeFunction (solo vía URL).
if ! aws lambda get-policy --function-name "$FUNCION" --query Policy --output text 2>/dev/null | grep -q url-publica-invocar; then
  aws lambda add-permission --function-name "$FUNCION" --statement-id url-publica-invocar \
    --action lambda:InvokeFunction --principal "*" --invoked-via-function-url >/dev/null
fi
URL="$(aws lambda get-function-url-config --function-name "$FUNCION" --query FunctionUrl --output text)"

# ── 7. Ping cada 5 minutos para que no se enfríe ────────────────────────────
if ! aws iam get-role --role-name "$ROL_PING" >/dev/null 2>&1; then
  aws iam create-role --role-name "$ROL_PING" --assume-role-policy-document \
    '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"scheduler.amazonaws.com"},"Action":"sts:AssumeRole"}]}' \
    --tags Key=Project,Value=akaike-matias-web >/dev/null
  sleep 10
fi
aws iam put-role-policy --role-name "$ROL_PING" --policy-name invocar --policy-document \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":\"lambda:InvokeFunction\",\"Resource\":\"arn:aws:lambda:${AWS_REGION}:${CUENTA}:function:${FUNCION}\"}]}"
EVENTO='{"version":"2.0","routeKey":"$default","rawPath":"/api/health","rawQueryString":"","headers":{"host":"despierta","user-agent":"despierta"},"requestContext":{"http":{"method":"GET","path":"/api/health","protocol":"HTTP/1.1","sourceIp":"127.0.0.1","userAgent":"despierta"},"requestId":"despierta","routeKey":"$default","stage":"$default","accountId":"anonymous","apiId":"despierta","domainName":"despierta","domainPrefix":"despierta","time":"01/Jan/2026:00:00:00 +0000","timeEpoch":0},"isBase64Encoded":false}'
OBJETIVO="$("$PYTHON_BIN" -c 'import json,sys; print(json.dumps({"Arn":sys.argv[1],"RoleArn":sys.argv[2],"Input":sys.argv[3]}))' \
  "arn:aws:lambda:${AWS_REGION}:${CUENTA}:function:${FUNCION}" "arn:aws:iam::${CUENTA}:role/${ROL_PING}" "$EVENTO")"
if aws scheduler get-schedule --name "$PING" >/dev/null 2>&1; then
  aws scheduler update-schedule --name "$PING" --schedule-expression "rate(5 minutes)" \
    --flexible-time-window Mode=OFF --target "$OBJETIVO" >/dev/null
else
  aws scheduler create-schedule --name "$PING" --schedule-expression "rate(5 minutes)" \
    --flexible-time-window Mode=OFF --target "$OBJETIVO" >/dev/null
fi

# ── 8. Prueba ───────────────────────────────────────────────────────────────
SALUD="$(curl -s --max-time 30 "${URL%/}/api/health")"
log "salud: $SALUD"
echo "$SALUD" | grep -q "\"build_sha\":\"${COMMIT}\"" || { log "ERROR: la salud no devuelve el commit desplegado"; exit 1; }
log "listo: ${URL}"
