# Frontend Helm Chart

This Helm chart deploys the Todo Chatbot frontend service on Kubernetes.

## Chart Structure

This chart follows Helm 3.x standards and includes:

- **Chart.yaml**: Chart metadata and version information
- **values.yaml**: Default configuration values
- **.helmignore**: Files to ignore when packaging the chart
- **templates/**: Kubernetes manifest templates
  - `_helpers.tpl`: Template helper functions
  - `deployment.yaml`: Deployment resource for the frontend pods
  - `service.yaml`: Service resource for network access
  - `serviceaccount.yaml`: ServiceAccount for pod identity
  - `ingress.yaml`: Ingress resource (optional, disabled by default)
  - `hpa.yaml`: HorizontalPodAutoscaler (optional, disabled by default)
  - `NOTES.txt`: Post-installation instructions

## Installation

### Prerequisites

- Kubernetes cluster (Minikube for local development)
- Helm 3.x installed
- Frontend Docker image built and available

### Install the Chart

```bash
# Install with default values
helm install frontend ./k8s-deployment/helm-charts/frontend

# Install with custom values
helm install frontend ./k8s-deployment/helm-charts/frontend -f custom-values.yaml

# Install with inline value overrides
helm install frontend ./k8s-deployment/helm-charts/frontend \
  --set image.tag=v1.0.0 \
  --set replicaCount=2
```

## Configuration

### Key Configuration Values

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replicaCount` | Number of frontend replicas | `1` |
| `image.repository` | Frontend image repository | `frontend` |
| `image.tag` | Frontend image tag | `""` (uses appVersion) |
| `image.pullPolicy` | Image pull policy | `IfNotPresent` |
| `service.type` | Kubernetes service type | `ClusterIP` |
| `service.port` | Service port | `3000` |
| `service.targetPort` | Container port | `3000` |
| `env` | Environment variables | See values.yaml |

### Environment Variables

The chart includes default environment variables:

- `NEXT_PUBLIC_API_URL`: Backend API URL (default: `http://backend:8000`)
- `NODE_ENV`: Node environment (default: `production`)

### Resource Management

Resources can be configured in `values.yaml`:

```yaml
resources:
  limits:
    cpu: 200m
    memory: 256Mi
  requests:
    cpu: 100m
    memory: 128Mi
```

### Autoscaling

Enable horizontal pod autoscaling:

```yaml
autoscaling:
  enabled: true
  minReplicas: 1
  maxReplicas: 5
  targetCPUUtilizationPercentage: 80
```

### Ingress

Enable ingress for external access:

```yaml
ingress:
  enabled: true
  className: nginx
  hosts:
    - host: frontend.local
      paths:
        - path: /
          pathType: Prefix
```

## Upgrading

```bash
# Upgrade with new values
helm upgrade frontend ./k8s-deployment/helm-charts/frontend

# Upgrade with custom values file
helm upgrade frontend ./k8s-deployment/helm-charts/frontend -f custom-values.yaml
```

## Uninstalling

```bash
helm uninstall frontend
```

## Validation

### Lint the Chart

```bash
helm lint ./k8s-deployment/helm-charts/frontend
```

### Dry Run

```bash
helm install frontend ./k8s-deployment/helm-charts/frontend --dry-run --debug
```

### Template Rendering

```bash
helm template frontend ./k8s-deployment/helm-charts/frontend
```

## Health Checks

The chart includes:

- **Liveness Probe**: HTTP GET on `/` (port 3000)
  - Initial delay: 30 seconds
  - Period: 10 seconds
  - Timeout: 5 seconds
  - Failure threshold: 3
  
- **Readiness Probe**: HTTP GET on `/` (port 3000)
  - Initial delay: 10 seconds
  - Period: 5 seconds
  - Timeout: 3 seconds
  - Failure threshold: 3

## Service Communication

The frontend service communicates with the backend service using Kubernetes DNS:
- Backend URL: `http://backend:8000`

This assumes the backend service is deployed in the same namespace with the name `backend`.

## Notes

- This chart is designed for use with Minikube for local development
- The image is expected to be available in the Minikube Docker registry
- For production use, adjust resource limits, enable ingress, and configure proper image repositories
