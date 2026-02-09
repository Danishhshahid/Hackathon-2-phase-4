# Quickstart Guide: Local Kubernetes Deployment of Cloud-Native Todo Chatbot

## Prerequisites

Before starting the deployment, ensure you have the following tools installed and running:

1. **Docker Desktop**: With Kubernetes disabled (Minikube will provide the cluster)
2. **Minikube**: Latest version installed
3. **Helm**: Version 3.x installed
4. **kubectl**: Installed and configured
5. **kubectl-ai**: Required AI-assisted Kubernetes tool
6. **Internet Access**: For pulling base images and dependencies

## Environment Setup

### 1. Start Minikube
```bash
minikube start --cpus=4 --memory=8192 --disk-size=20g
```

### 2. Verify Kubernetes Connection
```bash
kubectl cluster-info
kubectl get nodes
```

### 3. Verify Helm Installation
```bash
helm version
```

### 4. Test kubectl-ai (if available)
```bash
kubectl-ai --help
```

## Deployment Steps

### 1. Prepare the Source Code
Ensure you have the Phase II (frontend/backend) and Phase III (chatbot) directories available in your workspace.

### 2. Containerize Services Using AI Assistance

#### Frontend Service
- Use Docker AI (Gordon) or Claude Code to generate Dockerfile for the frontend
- Build the frontend image:
```bash
# Navigate to frontend directory
cd path/to/frontend
# Build and tag the image for Minikube
eval $(minikube docker-env)
docker build -t todo-frontend:latest .
```

#### Backend Service
- Use Docker AI (Gordon) or Claude Code to generate Dockerfile for the backend
- Build the backend image:
```bash
# Navigate to backend directory
cd path/to/backend
# Build and tag the image for Minikube
eval $(minikube docker-env)
docker build -t todo-backend:latest .
```

#### Chatbot Service
- Use Docker AI (Gordon) or Claude Code to generate Dockerfile for the chatbot
- Build the chatbot image:
```bash
# Navigate to chatbot directory
cd path/to/chatbot
# Build and tag the image for Minikube
eval $(minikube docker-env)
docker build -t todo-chatbot:latest .
```

### 3. Generate Helm Charts

#### Using kubectl-ai or Claude Code:
- Create Helm chart structure for each service:
  - Frontend Helm chart
  - Backend Helm chart
  - Chatbot Helm chart

Each chart should include:
- Chart.yaml with name and version
- values.yaml with configurable parameters
- templates/ directory with:
  - deployment.yaml
  - service.yaml
  - (optional) ingress.yaml
  - (optional) configmap.yaml for environment variables

### 4. Install Helm Charts

#### Backend Service First (due to dependencies)
```bash
helm install todo-backend ./helm-charts/backend --values ./helm-charts/backend/values.yaml
```

#### Chatbot Service Second (if backend-dependent)
```bash
helm install todo-chatbot ./helm-charts/chatbot --values ./helm-charts/chatbot/values.yaml
```

#### Frontend Service Last
```bash
helm install todo-frontend ./helm-charts/frontend --values ./helm-charts/frontend/values.yaml
```

### 5. Verify Deployment

#### Check Pod Status
```bash
kubectl get pods
```

#### Check Services
```bash
kubectl get services
```

#### Check Helm Releases
```bash
helm list
```

### 6. Access the Application

#### Get Frontend Service URL
```bash
minikube service todo-frontend --url
```

Or if using NodePort:
```bash
kubectl get service todo-frontend
# Then access http://<minikube-ip>:<nodeport>
```

## AI-Assisted Operations

### Using kubectl-ai for Management
```bash
# Scale a service
kubectl-ai "scale deployment todo-frontend --replicas=2"

# Get service status
kubectl-ai "get pods with status Running"

# Debug failing pods
kubectl-ai "why are my backend pods crashing?"
```

### Using Kagent for Optimization (if available)
- Run cluster analysis
- Get resource optimization suggestions
- Monitor deployment health

## Troubleshooting

### Common Issues and Solutions

1. **Images not found in Minikube**
   - Ensure you ran `eval $(minikube docker-env)` before building
   - Verify images exist: `docker images | grep todo-`

2. **Services can't communicate**
   - Check service names and ports in your values.yaml
   - Verify environment variables point to correct service names

3. **Insufficient resources**
   - Increase Minikube resources during startup
   - Reduce resource requests in Helm chart values

4. **Helm installation failures**
   - Check syntax in your Helm templates
   - Verify values.yaml parameters match template expectations

### Verification Commands
```bash
# Check all resources
kubectl get all

# Check deployment status
kubectl rollout status deployment/todo-frontend

# Check logs
kubectl logs deployment/todo-frontend

# Port forward for direct access (for debugging)
kubectl port-forward service/todo-frontend 3000:80
```

## Cleanup

To remove all deployed resources:
```bash
helm uninstall todo-frontend
helm uninstall todo-backend
helm uninstall todo-chatbot
```

To stop Minikube:
```bash
minikube stop
```

## Next Steps

Once deployed successfully:
1. Test end-to-end functionality of the Todo Chatbot
2. Adjust resource allocations based on actual usage
3. Fine-tune service configurations
4. Document any configuration changes made during deployment