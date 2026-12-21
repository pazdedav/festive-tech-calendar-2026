# az login
# az account set --subscription "<subscription-id>"
export AZURE_SUBSCRIPTION_ID="$(az account show --query id -o tsv)"
export AZURE_REGION="swedencentral"
export AZURE_RESOURCE_GROUP="rg-workshop-dev-swedencentral-001"
export AZURE_SANDBOX_GROUP="sbox-workshop-dev-swedencentral-001"
az group create --name "$AZURE_RESOURCE_GROUP" --location "$AZURE_REGION"
az deployment group create \
  --resource-group "$AZURE_RESOURCE_GROUP" \
  --template-file "../infra/main.bicep" \
  --parameters location="$AZURE_REGION" sandboxGroupName="$AZURE_SANDBOX_GROUP"

GROUP_ID="/subscriptions/$AZURE_SUBSCRIPTION_ID/resourceGroups/$AZURE_RESOURCE_GROUP/providers/Microsoft.App/sandboxGroups/$AZURE_SANDBOX_GROUP"
USER_OBJECT_ID="$(az ad signed-in-user show --query id -o tsv)"
az role assignment create \
  --assignee-object-id "$USER_OBJECT_ID" \
  --assignee-principal-type User \
  --role "Container Apps SandboxGroup Data Owner" \
  --scope "$GROUP_ID"

