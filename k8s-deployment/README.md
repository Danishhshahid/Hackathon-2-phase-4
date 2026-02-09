# Kubernetes Deployment - Todo Chatbot

This directory contains all the necessary files and scripts for deploying the Todo Chatbot application on a local Kubernetes cluster using Minikube and Helm.

## 📁 Directory Structure

```
k8s-deployment/
├── bin/                          # Binary executables
│   └── minikube.exe             # Minikube executable for Windows
├── helm-charts/                  # Helm charts for all services
│   ├── frontend/                # Frontend service Helm chart
│   │   ├── templates/           # Kubernetes resource templates
│   │   ├── Chart.yaml          # Chart metadata
│   │   └── values.yaml         # Default configuration values
│   ├── backend/                 # Backend service Helm chart
│   │   ├── templates/           # Kubernetes resource templates
│   │   ├── Chart.yaml          # Chart metadata
│   │   └── values.yaml         # Default configuration values
│   └── chatbot/                 # Chatbot service Helm chart
│       ├── templates/           # Kubernetes resource templates
│       ├── Chart.yaml          # Chart metadata
│       └── values.yaml         # Default configuration values
├── install-helm-charts.ps1      # Automated installation script
├── verify-installation.ps1      # Installation verification script
├── HELM_INSTALLATION_GUIDE.md   # Detailed installation guide
└── README.md                    # This file
```

## 🚀 Quick Start

### Prerequisites

Before you begin, ensure you have the following installed and running:

1. **Docker Desktop** - Must be running
2. **Minikube** - Available in `bin/minikube.exe`
3. **Helm** - Version 3.x or higher
4. **kubectl** - Configured to connect to Minikube

### Installation Methods

#### Method 1: Automated Installation (Recommended)

Use the PowerShell installation script for a fully automated installation:

```powershell
# Basic installation (assumes images are already built)
.\k8s-deployment\install-helm-charts.ps1

# Installation with image building
.\k8s-deployment\install-helm-charts.ps1 -BuildImages

# Skip prerequisite checks (if you're sure everything is ready)
.\k8s-deployment\install-helm-charts.ps1 -SkipPrerequisiteCheck
```

#### Method 2: Manual Installation

Follow the detailed step-by-step guide in [HELM_INSTALLATION_GUIDE.md](./HELM_INSTALLATION_GUIDE.md)

### Verification

After installation, verify that everything is working correctly:

```powershell
# Basic verification
.\k8s-deployment\verify-installation.ps1

# Detailed verification with service communication tests
.\k8s-deployment\verify-installation.ps1 -Detailed

# Show pod logs
.\k8s-deployment\verify-installation.ps1 -ShowLogs
```

## 📋 What Gets Installed

The installation process deploys three services:

### 1. Frontend Service
- **Chart**: `helm-charts/frontend`
- **Image**: `frontend:latest`
- **Port**: 3000
- **Type**: ClusterIP
- **Description**: Next.js-based user interface for the Todo Chatbot

### 2. Backend Service
- **Chart**: `helm-charts/backend`
- **Image**: `backend:latest`
- **Port**: 8000
- **Type**: ClusterIP
- **Description**: FastAPI-based backend API for task management

### 3. Chatbot Service
- **Chart**: `helm-charts/chatbot`
- **Image**: `chatbot:latest`
- **Port**: 8000
- **Type**: ClusterIP
- **Description**: AI-powered chatbot service for conversational task management

## 🔧 Configuration

Each service can be configured by modifying its `values.yaml` file:

- **Frontend**: `helm-charts/frontend/values.yaml`
- **Backend**: `helm-charts/backend/values.yaml`
- **Chatbot**: `helm-charts/chatbot/values.yaml`

### Common Configuration Options

```yaml
# Number of replicas
replicaCount: 1

# Docker image configuration
image:
  repository: frontend
  pullPolicy: IfNotPresent
  tag: "latest"

# Service configuration
service:
  type: ClusterIP
  port: 3000

# Resource limits
resources:
  limits:
    cpu: 500m
    memory: 512Mi
  requests:
    cpu: 250m
    memory: 256Mi

# Environment variables
env:
  - name: NODE_ENV
    value: "production"
```

### Updating Configuration

To update configuration after installation:

```powershell
# Update frontend configuration
helm upgrade frontend ./k8s-deployment/helm-charts/frontend --set replicaCount=2

# Update backend configuration
helm upgrade backend ./k8s-deployment/helm-charts/backend --set image.tag=v1.1.0

# Update chatbot configuration
helm upgrade chatbot ./k8s-deployment/helm-charts/chatbot --set resources.limits.memory=1Gi
```

## 🌐 Accessing the Application

### Method 1: Port Forwarding (Recommended)

Forward the frontend service port to your local machine:

```powershell
kubectl port-forward svc/frontend 3000:3000
```

Then access the application at: http://localhost:3000

### Method 2: Minikube Service

Use Minikube's built-in service command to open the frontend in your browser:

```powershell
.\k8s-deployment\bin\minikube.exe service frontend
```

This will automatically open the service in your default browser.

## 📊 Monitoring and Debugging

### Check Status

```powershell
# List all Helm releases
helm list

# Check pod status
kubectl get pods

# Check service status
kubectl get svc

# Check deployment status
kubectl get deployments
```

### View Logs

```powershell
# Frontend logs
kubectl logs -l app.kubernetes.io/name=frontend

# Backend logs
kubectl logs -l app.kubernetes.io/name=backend

# Chatbot logs
kubectl logs -l app.kubernetes.io/name=chatbot

# Follow logs in real-time
kubectl logs -f <pod-name>
```

### Describe Resources

```powershell
# Describe a pod
kubectl describe pod <pod-name>

# Describe a service
kubectl describe svc <service-name>

# Describe a deployment
kubectl describe deployment <deployment-name>
```

### Common Issues

#### Pods Not Starting

**Symptom**: Pods stuck in `Pending`, `ImagePullBackOff`, or `CrashLoopBackOff` state

**Solutions**:
1. Check pod events: `kubectl describe pod <pod-name>`
2. Check pod logs: `kubectl logs <pod-name>`
3. Verify images are available: `docker images`
4. Ensure Docker is using Minikube's registry

#### Service Communication Issues

**Symptom**: Services cannot communicate with each other

**Solutions**:
1. Check service endpoints: `kubectl get endpoints`
2. Test DNS resolution: `kubectl run test-pod --rm -it --image=busybox --restart=Never -- nslookup backend`
3. Verify service names in environment variables

#### Minikube Not Running

**Symptom**: `kubectl` cannot connect to cluster

**Solutions**:
1. Check Minikube status: `.\k8s-deployment\bin\minikube.exe status`
2. Start Minikube: `.\k8s-deployment\bin\minikube.exe start --cpus=4 --memory=8192`
3. Verify context: `kubectl config current-context`

## 🗑️ Uninstallation

To remove all installed Helm charts:

```powershell
# Uninstall all charts
helm uninstall frontend backend chatbot

# Verify removal
kubectl get pods
helm list
```

To completely clean up the Minikube cluster:

```powershell
# Delete the Minikube cluster
.\k8s-deployment\bin\minikube.exe delete

# Start fresh
.\k8s-deployment\bin\minikube.exe start --cpus=4 --memory=8192
```

## 📚 Documentation

- **[HELM_INSTALLATION_GUIDE.md](./HELM_INSTALLATION_GUIDE.md)** - Comprehensive installation guide with detailed steps
- **[Helm Charts Documentation](./helm-charts/)** - Individual chart documentation
- **[Spec Documentation](../specs/4-k8s-deployment/)** - Feature specification and requirements

## 🔐 Security Considerations

### Development vs Production

The current configuration is optimized for local development. For production deployments:

1. **Use Kubernetes Secrets** for sensitive data:
   ```powershell
   kubectl create secret generic backend-secrets \
     --from-literal=database-url='your-db-url' \
     --from-literal=jwt-secret-key='your-jwt-secret' \
     --from-literal=openrouter-api-key='your-api-key'
   ```

2. **Enable TLS/HTTPS** for ingress

3. **Set Resource Limits** to prevent resource exhaustion

4. **Use Network Policies** to restrict inter-service communication

5. **Enable RBAC** for fine-grained access control

6. **Scan Images** for vulnerabilities before deployment

## 🎯 Success Criteria

Installation is successful when:

- ✅ All three Helm releases are listed in `helm list`
- ✅ All pods are in `Running` state
- ✅ All services are created and have endpoints
- ✅ Pod logs show no critical errors
- ✅ Services can communicate with each other
- ✅ Frontend is accessible via port forwarding or Minikube service

## 🤝 Contributing

When making changes to the Helm charts:

1. Update the chart version in `Chart.yaml`
2. Document changes in the chart's `README.md`
3. Test changes locally before committing
4. Update this README if adding new features or scripts

## 📞 Support

For issues or questions:

- Check pod logs: `kubectl logs <pod-name>`
- Check pod events: `kubectl describe pod <pod-name>`
- Review Helm chart values: `helm get values <release-name>`
- Consult the [HELM_INSTALLATION_GUIDE.md](./HELM_INSTALLATION_GUIDE.md)
- Review the spec documentation in `specs/4-k8s-deployment/`

## 📝 Notes

- **Image Pull Policy**: Set to `IfNotPresent` to use local images
- **Service Type**: All services use `ClusterIP` for internal communication
- **Replicas**: Default is 1 replica per service (suitable for local development)
- **Resources**: No resource limits set by default (suitable for Minikube)
- **Secrets**: Environment variables are configured in `values.yaml` (use Kubernetes secrets for production)

## 🔄 Next Steps

After successful installation:

1. ✅ Configure service discovery (User Story 3)
2. ✅ Test end-to-end functionality
3. ✅ Set up monitoring and logging
4. ✅ Configure resource limits and autoscaling
5. ✅ Implement health checks and readiness probes
6. ✅ Deploy to a production Kubernetes cluster

---

**Last Updated**: 2026-02-09
**Status**: Ready for Use
**Version**: 1.0.0
