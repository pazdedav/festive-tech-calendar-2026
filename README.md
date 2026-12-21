# Santa's Workshop MicroVM Demo

![Santa's Workshop MicroVM Demo](./assets/festive2026.png)

A small Python demonstration of a custom agent that executes untrusted
model-generated Python in an Azure Container Apps Sandbox. The workshop agent
uses a tool call to calculate toy shortages, stores the report in the isolated
sandbox, and verifies that the report survives a stop and resume cycle.

This project accompanies the Festive Tech Calendar 2026 blog post
[**All I Want for Christmas Is a MicroVM: Custom Agents in Azure Container Apps Sandboxes**](https://azurescholar.cloud/all-i-want-for-christmas-is-a-microvm).

## How it works

1. Azure resources are provisioned in the `swedencentral` region.
2. An Azure OpenAI chat deployment receives inventory instructions and exposes
   a `run_python` tool.
3. The host Python program authenticates with `DefaultAzureCredential`.
4. It creates a Python 3.12 sandbox in the Sandbox Group with enforced
   default-deny egress.
5. The model-generated Python reads `/tmp/inventory.csv` and writes
   `/tmp/report.txt`.
6. The host reads the report, stops and resumes the sandbox, and confirms that
   the report is preserved.

The generated code is not trusted and is always executed inside the isolated
sandbox. Model credentials are not passed into it.

## Prerequisites

- An Azure subscription
- Azure CLI
- Python 3
- An Azure OpenAI resource and a chat deployment that supports tool calling
- The following Azure permissions:
  - Permission to create a resource group and Sandbox Group
  - `Container Apps SandboxGroup Data Owner` or equivalent data-plane access

Authenticate before running the demo:

```bash
az login
az account set --subscription "<subscription-id>"
```

## Deploy the Sandbox Group

The included Bicep template creates a `Microsoft.App/sandboxGroups` resource:

```bash
cd scripts
./deploy.sh
```

The script creates `rg-workshop-dev-swedencentral-001` and
`sbox-workshop-dev-swedencentral-001`. Update the resource names and region in
the script if needed.

## Run the workshop agent

The run script creates a virtual environment, installs the demo dependencies,
and launches [workshop.py](./workshop.py):

```bash
./run.sh
```

It requires these environment variables:

| Variable                  | Description                                 |
| ------------------------- | ------------------------------------------- |
| `AZURE_OPENAI_ENDPOINT`   | Azure OpenAI resource endpoint              |
| `AZURE_OPENAI_DEPLOYMENT` | Tool-calling chat model deployment name     |
| `AZURE_REGION`            | Azure region containing the Sandbox Group   |
| `AZURE_SUBSCRIPTION_ID`   | Azure subscription ID                       |
| `AZURE_RESOURCE_GROUP`    | Resource group containing the Sandbox Group |
| `AZURE_SANDBOX_GROUP`     | Sandbox Group name                          |

The script obtains the subscription ID from the active Azure CLI session and
does not use an API key or other embedded credential.

## Repository files

- [`workshop.py`](./workshop.py) - host-side custom agent and sandbox lifecycle
- [`infra/main.bicep`](./infra/main.bicep) - Sandbox Group infrastructure
- [`scripts/deploy.sh`](./scripts/deploy.sh) - Azure CLI deployment helper
- [`run.sh`](./run.sh) - local virtual environment and demo launcher

## Security notes

- Use Azure authentication and role-based access control; do not add API keys or
  Azure credentials to source control.
- The sandbox starts with enforced default-deny egress and full traffic
  inspection.
- The generated report and sandbox output are treated as untrusted.

## Cleanup

Delete the resource group to remove the demo resources:

```bash
az group delete \
  --name rg-workshop-dev-swedencentral-001 \
  --yes \
  --no-wait
```
