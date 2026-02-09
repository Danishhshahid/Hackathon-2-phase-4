# Helm Charts Installation Guide

## Overview

This guide provides step-by-step instructions for installing all Helm charts (frontend, backend, chatbot) on Minikube for the Todo Chatbot application.

## Prerequisites

Before installing the Helm charts, ensure the following prerequisites are met:

### 1. Docker Desktop
- **Status**: Must be running
- **Verification**: 
  ```powershell
  docker version
  ```
- **Expected Output**: Both Client and Server versions should be displayed
- **Action if not running**: Start Docker Desktop from Windows Start Menu

### 2. Minikube
- **Status**: Must be running with adequate resources
- **Verification**:
  ```powershell
  .\k8s-deployment\bin\minikube.exe status
  ```
- **Expected Output**: 
  ```
  minikube
  type: Control Plane
  host: Running
  kubelet: Running
  apiserver: Running
  kubeconfig: Configured
  ```
- **Action if not running**: Start Minikube with:
  ```powershell
  .\k8s-deployment\bin\minikube.exe start --cpus=4 --memory=8192
  ```

### 3. Helm
- **Status**: Must be installed (version 3.x or higher)
- **Verification**:
  ```powershell
  helm version
  ```
- **Expected Output**: Version 3.x or 4.x
- **Current Version**: v4.1.0 ✅

### 4. kubectl
- **Status**: Must be configured to connect to Minikube
- **Verification**:
  ```powershell
  kubectl cluster-info
  kubectl config current-context
  ```
- **Expected Output**: 
  - Cluster info showing Kubernetes control plane
  - Current context: `minikube`

### 5. Docker Images
- **Status**: All service images must be built and available in Minikube's Docker registry
- **Required Images**:
  - `frontend:latest` or `frontend:<version>`
  - `backend:latest` or `backend:<version>`
  - `chatbot:latest` or `chatbot:<version>` (Note: May be same as backend)

## Pre-Installation Checklist

Run this checklist before proceeding with installation:

```powershell
# 1. Check Docker Desktop
docker version

# 2. Check Minikube status
.\k8s-deployment\bin\minikube.exe status

# 3. Check kubectl connectivity
kubectl cluster-info

# 4. Check Helm version
helm version

# 5. Verify current context is minikube
kubectl config current-context

# 6. Check available Docker images in Minikube
# First, configure Docker to use Minikube's registry
& .\k8s-deployment\bin\minikube.exe -p minikube docker-env --shell powershell | Invoke-Expression

# Then list images
docker images | Select-String -Pattern "frontend|backend|chatbot"
```

## Installation Steps

### Step 1: Configure Docker Environment

Configure your Docker CLI to use Minikube's Docker daemon:

```powershell
# Set Docker environment to use Minikube's registry
& .\k8s-deployment\bin\minikube.exe -p minikube docker-env --shell powershell | Invoke-Expression

# Verify the configuration
docker version
```

### Step 2: Build Docker Images (if not already built)

If the Docker images are not available in Minikube's registry, build them:

```powershell
# Build frontend image
docker build -t frontend:latest ./frontend

# Build backend image
docker build -t backend:latest ./backend

# Build chatbot image (if separate from backend)
# Note: If chatbot is part of backend, skip this step
docker build -t chatbot:latest ./chatbot
```

### Step 3: Install Frontend Helm Chart

Install the frontend service using Helm:

```powershell
# Install frontend chart
helm install frontend ./k8s-deployment/helm-charts/frontend

# Verify installation
kubectl get pods -l app.kubernetes.io/name=frontend
kubectl get svc -l app.kubernetes.io/name=frontend
```

**Expected Output**:
- Pod status: `Running`
- Service type: `ClusterIP`
- Service port: `3000`

### Step 4: Install Backend Helm Chart

Install the backend service using Helm:

```powershell
# Install backend chart
helm install backend ./k8s-deployment/helm-charts/backend

# Verify installation
kubectl get pods -l app.kubernetes.io/name=backend
kubectl get svc -l app.kubernetes.io/name=backend
```

**Expected Output**:
- Pod status: `Running`
- Service type: `ClusterIP`
- Service port: `8000`

### Step 5: Install Chatbot Helm Chart

Install the chatbot service using Helm:

```powershell
# Install chatbot chart
helm install chatbot ./k8s-deployment/helm-charts/chatbot

# Verify installation
kubectl get pods -l app.kubernetes.io/name=chatbot
kubectl get svc -l app.kubernetes.io/name=chatbot
```

**Expected Output**:
- Pod status: `Running`
- Service type: `ClusterIP`
- Service port: `8000`

### Step 6: Verify All Installations

Check the status of all deployed services:

```powershell
# List all Helm releases
helm list

# Check all pods
kubectl get pods

# Check all services
kubectl get svc

# Check deployment status
kubectl get deployments

# View detailed pod information
kubectl describe pods
```

**Expected Output**:
```
NAME                        READY   STATUS    RESTARTS   AGE
frontend-xxxxxxxxxx-xxxxx   1/1     Running   0          2m
backend-xxxxxxxxxx-xxxxx    1/1     Running   0          2m
chatbot-xxxxxxxxxx-xxxxx    1/1     Running   0          2m
```

## Post-Installation Verification

### 1. Check Pod Logs

Verify that services are starting correctly:

```powershell
# Frontend logs
kubectl logs -l app.kubernetes.io/name=frontend

# Backend logs
kubectl logs -l app.kubernetes.io/name=backend

# Chatbot logs
kubectl logs -l app.kubernetes.io/name=chatbot
```

### 2. Test Service Communication

Verify that services can communicate with each other:

```powershell
# Test backend health endpoint
kubectl run test-pod --rm -it --image=curlimages/curl --restart=Never -- curl http://backend:8000/health

# Test chatbot health endpoint
kubectl run test-pod --rm -it --image=curlimages/curl --restart=Never -- curl http://chatbot:8000/health
```

### 3. Access Frontend Service

To access the frontend service from your local machine:

```powershell
# Option 1: Port forwarding
kubectl port-forward svc/frontend 3000:3000

# Then access: http://localhost:3000

# Option 2: Minikube service (opens in browser)
.\k8s-deployment\bin\minikube.exe service frontend
```

## Configuration Updates

To update configuration values after installation:

```powershell
# Update frontend configuration
helm upgrade frontend ./k8s-deployment/helm-charts/frontend --set replicaCount=2

# Update backend configuration
helm upgrade backend ./k8s-deployment/helm-charts/backend --set env[0].value="new-value"

# Update chatbot configuration
helm upgrade chatbot ./k8s-deployment/helm-charts/chatbot --set replicaCount=2
```

## Troubleshooting

### Pods Not Starting

If pods are not starting, check the events and logs:

```powershell
# Check pod events
kubectl describe pod <pod-name>

# Check pod logs
kubectl logs <pod-name>

# Check if images are available
docker images
```

**Common Issues**:
- **ImagePullBackOff**: Image not found in Minikube's registry
  - Solution: Build images using Minikube's Docker daemon
- **CrashLoopBackOff**: Application failing to start
  - Solution: Check logs for errors, verify environment variables

### Service Communication Issues

If services cannot communicate:

```powershell
# Check service endpoints
kubectl get endpoints

# Test DNS resolution
kubectl run test-pod --rm -it --image=busybox --restart=Never -- nslookup backend
```

### Helm Installation Failures

If Helm installation fails:

```powershell
# Check Helm release status
helm status <release-name>

# View Helm release history
helm history <release-name>

# Rollback if needed
helm rollback <release-name> <revision>
```

## Uninstallation

To remove all Helm charts:

```powershell
# Uninstall frontend
helm uninstall frontend

# Uninstall backend
helm uninstall backend

# Uninstall chatbot
helm uninstall chatbot

# Verify removal
kubectl get pods
helm list
```

## Quick Reference Commands

```powershell
# List all Helm releases
helm list

# Get pod status
kubectl get pods

# Get service status
kubectl get svc

# View pod logs
kubectl logs <pod-name>

# Describe pod
kubectl describe pod <pod-name>

# Port forward to service
kubectl port-forward svc/<service-name> <local-port>:<service-port>

# Update Helm release
helm upgrade <release-name> <chart-path>

# Uninstall Helm release
helm uninstall <release-name>
```

## Success Criteria

Installation is successful when:

1. ✅ All three Helm releases are listed in `helm list`
2. ✅ All pods are in `Running` state
3. ✅ All services are created and have endpoints
4. ✅ Pod logs show no critical errors
5. ✅ Services can communicate with each other
6. ✅ Frontend is accessible via port forwarding or Minikube service

## Next Steps

After successful installation:

1. Configure service discovery (User Story 3)
2. Test end-to-end functionality
3. Set up monitoring and logging
4. Configure resource limits and autoscaling
5. Implement health checks and readiness probes

## Notes

- **Image Pull Policy**: Set to `IfNotPresent` to use local images
- **Service Type**: All services use `ClusterIP` for internal communication
- **Replicas**: Default is 1 replica per service
- **Resources**: No resource limits set by default (suitable for Minikube)
- **Secrets**: Environment variables are configured in values.yaml (use Kubernetes secrets for production)

## Support

For issues or questions:
- Check pod logs: `kubectl logs <pod-name>`
- Check pod events: `kubectl describe pod <pod-name>`
- Review Helm chart values: `helm get values <release-name>`
- Consult the spec documentation in `specs/4-k8s-deployment/`

---

**Last Updated**: 2026-02-09
**Status**: Ready for Installation
**Prerequisites**: Docker Desktop, Minikube, Helm 3.x+, kubectl
