#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
SUB=${1:?Usage: bash scripts/setup.sh SUBSCRIPTION_ID [environment-name]}
ENV_NAME=${2:-zeroops-lab}
[[ "$ENV_NAME" =~ ^[a-z][a-z0-9-]{2,25}$ ]] || { echo 'Use a 3–26 character lowercase environment name.'; exit 1; }
for tool in az azd git python3 npm node curl; do command -v "$tool" >/dev/null || { echo "Install $tool first (see README)."; exit 1; }; done
node -e "if(Number(process.versions.node.split('.')[0])<22)process.exit(1)" || { echo 'Node.js 22 or later is required.'; exit 1; }
az account set --subscription "$SUB"
az account show --query '{subscription:name,id:id,user:user.name}' -o table
azd config set auth.useAzCliAuth true
python3 -m venv .venv
.venv/bin/python -m pip install --quiet PyYAML==6.0.4
bash scripts/prepare-source.sh
azd env new "$ENV_NAME" --no-prompt
azd env set AZURE_SUBSCRIPTION_ID "$SUB"
azd env set AZURE_TENANT_ID "$(az account show --query tenantId -o tsv)"
azd env set AZURE_LOCATION eastus2
for provider in Microsoft.App Microsoft.OperationalInsights Microsoft.Insights Microsoft.ContainerRegistry Microsoft.ManagedIdentity; do
  az provider register --namespace "$provider" --subscription "$SUB" --wait --output none
done
echo 'Review the preview, Azure roles, and estimated cost before provisioning.'
azd provision --preview --no-prompt
printf 'Deploy these billable resources in this subscription? Type deploy: '
read -r answer
[[ "$answer" == deploy ]] || { echo 'Stopped before provisioning.'; exit 0; }
azd provision --no-prompt
