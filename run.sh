#!/usr/bin/env bash
set -euo pipefail

export AZURE_OPENAI_ENDPOINT="https://festive-techcalendar2026.openai.azure.com"
export AZURE_OPENAI_DEPLOYMENT="workshop-gpt-4-1-mini"
export AZURE_REGION="swedencentral"
export AZURE_SUBSCRIPTION_ID="$(az account show --query id -o tsv)"
export AZURE_RESOURCE_GROUP="rg-workshop-dev-swedencentral-001"
export AZURE_SANDBOX_GROUP="sbox-workshop-dev-swedencentral-001"

python3 -m venv .venv
source .venv/bin/activate
python -m pip install "azure-containerapps-sandbox==1.0.0b3" "openai==3.74.1"
python workshop.py