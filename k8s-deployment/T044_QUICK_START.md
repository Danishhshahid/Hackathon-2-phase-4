# T044 Quick Start - Test Configuration Updates

## 🚀 Quick Start Guide

This guide helps you quickly test Helm configuration updates for the Todo Chatbot services.

---

## Prerequisites

Before running tests:

1. ✅ **Docker Desktop** must be running
2. ✅ **Minikube** cluster must be started
3. ✅ **All Helm charts** must be installed (Task T043)

---

## Run Tests

### Option 1: Automated Testing (Recommended)

```powershell
# Test all services
.\k8s-deployment\test-helm-updates.ps1

# Test specific service
.\k8s-deployment\test-helm-updates.ps1 -TestService backend

# Test without rollback
.\k8s-deployment\test-helm-updates.ps1 -SkipRollback
```

### Option 2: Manual Testing

```powershell
# 1. Update replica count
helm upgrade frontend k8s-deployment/helm-charts/frontend --set replicaCount=2

# 2. Verify the update
kubectl get deployment frontend
kubectl get pods -l app.kubernetes.io/name=frontend

# 3. Check values
helm get values frontend

# 4. Rollback
helm rollback frontend
```

---

## What Gets Tested

The automated test script tests:

1. ✅ **Replica Count Updates** - Scale from 1 to 2 replicas
2. ✅ **Environment Variables** - Update service configuration
3. ✅ **Resource Limits** - Set CPU and memory limits
4. ✅ **Service Functionality** - Verify services work after updates
5. ✅ **Rollback** - Restore original configuration

---

## Expected Results

```
===============================================================
  Overall Results
===============================================================
[INFO] Total Tests: 15
[INFO] Passed: 15
[INFO] Failed: 0
[SUCCESS] All tests passed!

[INFO] Configuration updates via Helm values are working correctly.
[INFO] Services continue to function properly after updates.
```

---

## Common Update Commands

### Update Replica Count
```powershell
helm upgrade frontend k8s-deployment/helm-charts/frontend --set replicaCount=3
```

### Update Environment Variable
```powershell
# Create values file
echo "env:
  - name: LOG_LEVEL
    value: debug" > custom-values.yaml

# Apply update
helm upgrade backend k8s-deployment/helm-charts/backend -f custom-values.yaml
```

### Update Resource Limits
```powershell
helm upgrade backend k8s-deployment/helm-charts/backend \
  --set resources.limits.cpu=500m \
  --set resources.limits.memory=512Mi
```

### Rollback Changes
```powershell
# Rollback to previous version
helm rollback frontend

# Rollback to specific revision
helm rollback frontend 2
```

---

## Troubleshooting

### Docker Not Running
```
Error: failed to connect to the docker API
```
**Solution**: Start Docker Desktop from Windows Start Menu

### Minikube Not Running
```
Error: kubernetes cluster unreachable
```
**Solution**: Start Minikube
```powershell
.\k8s-deployment\bin\minikube.exe start
```

### Services Not Installed
```
Error: Helm release 'frontend' is not installed
```
**Solution**: Install Helm charts
```powershell
.\k8s-deployment\install-helm-charts.ps1 -BuildImages
```

---

## Documentation

For more details, see:

- **Complete Guide**: `k8s-deployment/CONFIGURATION_UPDATE_GUIDE.md`
- **Completion Report**: `k8s-deployment/T044_COMPLETION_REPORT.md`
- **Installation Guide**: `k8s-deployment/HELM_INSTALLATION_GUIDE.md`

---

## Next Steps

After completing T044:

1. ✅ Configuration updates are tested and working
2. ➡️ **Next**: T045 - Configure service discovery for frontend to backend communication
3. ➡️ **User Story 3**: Verify service communication (T045-T052)

---

**Task**: T044 [US2] Test configuration updates via Helm values  
**Status**: ✅ Complete
