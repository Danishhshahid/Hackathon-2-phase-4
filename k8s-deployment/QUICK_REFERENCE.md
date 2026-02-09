# Quick Reference - Helm Charts Installation

## 🚀 Installation Commands

### Prerequisites Check
```powershell
# Check Docker
docker version

# Check Minikube
.\k8s-deployment\bin\minikube.exe status

# Check kubectl
kubectl cluster-info

# Check Helm
helm version
```

### Start Minikube (if not running)
```powershell
.\k8s-deployment\bin\minikube.exe start --cpus=4 --memory=8192
```

### Configure Docker for Minikube
```powershell
& .\k8s-deployment\bin\minikube.exe -p minikube docker-env --shell powershell | Invoke-Expression
```

### Build Images (if needed)
```powershell
docker build -t frontend:latest ./frontend
docker build -t backend:latest ./backend
docker build -t chatbot:latest ./backend  # or ./chatbot if separate
```

### Install Helm Charts
```powershell
# Automated installation
.\k8s-deployment\install-helm-charts.ps1 -BuildImages

# Manual installation
helm install frontend ./k8s-deployment/helm-charts/frontend
helm install backend ./k8s-deployment/helm-charts/backend
helm install chatbot ./k8s-deployment/helm-charts/chatbot
```

### Verify Installation
```powershell
# Quick verification
.\k8s-deployment\verify-installation.ps1

# Detailed verification
.\k8s-deployment\verify-installation.ps1 -Detailed -ShowLogs
```

## 📊 Status Commands

```powershell
# List Helm releases
helm list

# Check pods
kubectl get pods

# Check services
kubectl get svc

# Check deployments
kubectl get deployments

# Check all resources
kubectl get all
```

## 🔍 Debugging Commands

```powershell
# View pod logs
kubectl logs <pod-name>
kubectl logs -l app.kubernetes.io/name=frontend
kubectl logs -f <pod-name>  # Follow logs

# Describe pod
kubectl describe pod <pod-name>

# Describe service
kubectl describe svc <service-name>

# Get pod events
kubectl get events --sort-by=.metadata.creationTimestamp

# Execute command in pod
kubectl exec -it <pod-name> -- /bin/sh
```

## 🌐 Access Commands

```powershell
# Port forward to frontend
kubectl port-forward svc/frontend 3000:3000

# Port forward to backend
kubectl port-forward svc/backend 8000:8000

# Open service in browser (Minikube)
.\k8s-deployment\bin\minikube.exe service frontend
```

## 🔄 Update Commands

```powershell
# Update Helm release
helm upgrade frontend ./k8s-deployment/helm-charts/frontend

# Update with new values
helm upgrade frontend ./k8s-deployment/helm-charts/frontend --set replicaCount=2

# Update with values file
helm upgrade frontend ./k8s-deployment/helm-charts/frontend -f custom-values.yaml

# Rollback to previous version
helm rollback frontend
```

## 🗑️ Cleanup Commands

```powershell
# Uninstall single chart
helm uninstall frontend

# Uninstall all charts
helm uninstall frontend backend chatbot

# Delete all pods
kubectl delete pods --all

# Delete Minikube cluster
.\k8s-deployment\bin\minikube.exe delete
```

## 🧪 Testing Commands

```powershell
# Test backend health
kubectl run test-pod --rm -it --image=curlimages/curl --restart=Never -- curl http://backend:8000/health

# Test chatbot health
kubectl run test-pod --rm -it --image=curlimages/curl --restart=Never -- curl http://chatbot:8000/health

# Test DNS resolution
kubectl run test-pod --rm -it --image=busybox --restart=Never -- nslookup backend
```

## 📝 Common Workflows

### Fresh Installation
```powershell
# 1. Start Minikube
.\k8s-deployment\bin\minikube.exe start --cpus=4 --memory=8192

# 2. Configure Docker
& .\k8s-deployment\bin\minikube.exe -p minikube docker-env --shell powershell | Invoke-Expression

# 3. Install charts
.\k8s-deployment\install-helm-charts.ps1 -BuildImages

# 4. Verify
.\k8s-deployment\verify-installation.ps1

# 5. Access frontend
kubectl port-forward svc/frontend 3000:3000
```

### Update Configuration
```powershell
# 1. Edit values.yaml
code k8s-deployment/helm-charts/frontend/values.yaml

# 2. Upgrade release
helm upgrade frontend ./k8s-deployment/helm-charts/frontend

# 3. Check status
kubectl get pods
kubectl logs -l app.kubernetes.io/name=frontend
```

### Troubleshoot Issues
```powershell
# 1. Check pod status
kubectl get pods

# 2. Describe problematic pod
kubectl describe pod <pod-name>

# 3. Check logs
kubectl logs <pod-name>

# 4. Check events
kubectl get events --sort-by=.metadata.creationTimestamp

# 5. Test service connectivity
kubectl run test-pod --rm -it --image=curlimages/curl --restart=Never -- curl http://backend:8000/health
```

### Complete Cleanup
```powershell
# 1. Uninstall all charts
helm uninstall frontend backend chatbot

# 2. Delete Minikube cluster
.\k8s-deployment\bin\minikube.exe delete

# 3. Verify cleanup
helm list
kubectl get all
```

## 🎯 Quick Troubleshooting

| Issue | Command | Solution |
|-------|---------|----------|
| Pod not starting | `kubectl describe pod <pod-name>` | Check events and logs |
| Image not found | `docker images` | Build images with Minikube's Docker |
| Service not accessible | `kubectl get endpoints` | Check if pod is running and ready |
| Minikube not running | `.\k8s-deployment\bin\minikube.exe status` | Start Minikube |
| Wrong context | `kubectl config current-context` | Switch to minikube context |
| Helm install fails | `helm list` | Check if release already exists |

## 📞 Help Commands

```powershell
# Helm help
helm --help
helm install --help
helm upgrade --help

# kubectl help
kubectl --help
kubectl get --help
kubectl describe --help

# Minikube help
.\k8s-deployment\bin\minikube.exe --help
.\k8s-deployment\bin\minikube.exe start --help
```

## 🔗 Useful Links

- **Helm Documentation**: https://helm.sh/docs/
- **Kubernetes Documentation**: https://kubernetes.io/docs/
- **Minikube Documentation**: https://minikube.sigs.k8s.io/docs/
- **kubectl Cheat Sheet**: https://kubernetes.io/docs/reference/kubectl/cheatsheet/

---

**Tip**: Save this file for quick reference during development and troubleshooting!
