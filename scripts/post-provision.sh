#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PY="$PWD/.venv/bin/python"
[[ -x "$PY" ]] || { echo 'Run scripts/setup.sh first to create the Python environment.'; exit 1; }
SUB=$(azd env get-value AZURE_SUBSCRIPTION_ID)
RG=$(azd env get-value AZURE_RESOURCE_GROUP)
ACR=$(azd env get-value AZURE_CONTAINER_REGISTRY_NAME)
API=$(azd env get-value CONTAINER_APP_NAME)
FE=$(azd env get-value FRONTEND_APP_NAME)
AGENT=$(azd env get-value SRE_AGENT_NAME)
ENDPOINT=$(azd env get-value SRE_AGENT_ENDPOINT)
[[ "$(az account show --query id -o tsv)" == "$SUB" ]] || { echo 'Azure CLI subscription differs from azd environment; stopping.'; exit 1; }
if [[ "${1:-}" != --configure-only ]]; then
  bash scripts/prepare-source.sh
  REGISTRY=$(az acr show -n "$ACR" --subscription "$SUB" --query loginServer -o tsv)
  az acr build -r "$ACR" --subscription "$SUB" -t grubify-api:lab -f src/grubify/GrubifyApi/Dockerfile src/grubify/GrubifyApi --no-logs -o none
  az containerapp update -n "$API" -g "$RG" --subscription "$SUB" --image "$REGISTRY/grubify-api:lab" -o none
  # Compile React locally; avoids the slow cloud webpack build seen during rehearsal.
  (cd src/grubify/grubify-frontend && npm ci --no-audit --no-fund && GENERATE_SOURCEMAP=false npm run build)
  "$PY" - <<'PY'
from pathlib import Path
import shutil
src=Path('src/grubify/grubify-frontend'); target=Path('.azure/frontend-image')
target.mkdir(parents=True,exist_ok=True)
shutil.copytree(src/'build',target/'build',dirs_exist_ok=True)
shutil.copy2(src/'nginx.conf',target/'nginx.conf')
text=(src/'Dockerfile').read_text().split('# Production stage',1)[1]
(target/'Dockerfile').write_text(text.replace('COPY --from=build /app/build /usr/share/nginx/html','COPY build /usr/share/nginx/html'))
PY
  az acr build -r "$ACR" --subscription "$SUB" -t grubify-frontend:lab -f .azure/frontend-image/Dockerfile .azure/frontend-image --no-logs -o none
  API_URL="https://$(az containerapp show -n "$API" -g "$RG" --subscription "$SUB" --query properties.configuration.ingress.fqdn -o tsv)"
  FE_URL="https://$(az containerapp show -n "$FE" -g "$RG" --subscription "$SUB" --query properties.configuration.ingress.fqdn -o tsv)"
  az containerapp update -n "$FE" -g "$RG" --subscription "$SUB" --image "$REGISTRY/grubify-frontend:lab" --set-env-vars "REACT_APP_API_BASE_URL=$API_URL/api" -o none
  az containerapp update -n "$API" -g "$RG" --subscription "$SUB" --set-env-vars "AllowedOrigins__0=$FE_URL" -o none
  azd env set CONTAINER_APP_URL "$API_URL"
  azd env set FRONTEND_APP_URL "$FE_URL"
fi
"$PY" scripts/configure-agent.py
SRE_LAB_ENDPOINT="$ENDPOINT" SRE_LAB_TOKEN="$(az account get-access-token --subscription "$SUB" --resource https://azuresre.dev --query accessToken -o tsv)" "$PY" scripts/verify-agent.py
echo "Portal: https://sre.azure.com/ — select $AGENT"
echo "Frontend: $(azd env get-value FRONTEND_APP_URL)"
echo "API: $(azd env get-value CONTAINER_APP_URL)"
echo "Resource group: $RG"
