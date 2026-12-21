@sys.description('Azure region in which the sandbox group is created.')
param location string = resourceGroup().location

@sys.description('Name of the sandbox group.')
@minLength(3)
@maxLength(63)
param sandboxGroupName string = 'sbg-workshop-dev-eastus2-001'

resource sandboxGroup 'Microsoft.App/sandboxGroups@2026-02-01-preview' = {
  name: sandboxGroupName
  location: location
  tags: {
    workload: 'christmas-workshop'
    environment: 'dev'
  }
}

output sandboxGroupId string = sandboxGroup.id
