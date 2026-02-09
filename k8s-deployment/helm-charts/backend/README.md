# Backend Helm Chart

This Helm chart deploys the Todo Chatbot Backend service on Kubernetes.

## Overview

The backend service is the application logic layer that processes requests and communicates with the chatbot service. It exposes a REST API for the frontend to consume.

## Prerequisites

- Kubernetes 1.19+
- Helm 3.x
- Backend Docker image built and available

## Installation

### Install the chart

```bash
helm install backend ./helm-charts/backend
```

### Install with custom values

```bash
helm install backend ./helm-charts/backend -f custom-values.yaml
```

### Install in a specific namespace

```bash
helm install backend ./helm-charts/backend --namespace todo-chatbot --create-namespace
```

## Configuration

The following table lists the configurable parameters of the backend chart and their default values.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replicaCount` | Number of backend replicas | `1` |
| `image.repository` | Backend image repository | `backend` |
| `image.tag` | Backend image tag | `""` (uses appVersion) |
| `image.pullPolicy` | Image pull policy | `IfNotPresent` |
| `service.type` | Kubernetes service type | `ClusterIP` |
| `service.port` | Service port | `8000` |
| `service.targetPort` | Container port | `8000` |
| `env` | Environment variables | See values.yaml |
| `resources` | CPU/Memory resource requests/limits | `{}` |
| `autoscaling.enabled` | Enable horizontal pod autoscaling | `false` |
| `ingress.enabled` | Enable ingress | `false` |

## Environment Variables

The backend service requires the following environment variables:

- `PORT`: The port the backend service listens on (default: 8000)
- `CHATBOT_SERVICE_URL`: URL of the chatbot service (default: http://chatbot:8001)

Additional environment variables can be configured in the `values.yaml` file under the `env` section.

## Upgrading

```bash
helm upgrade backend ./helm-charts/backend
```

## Uninstalling

```bash
helm uninstall backend
```

## Service Communication

The backend service communicates with:
- **Chatbot Service**: Via the `CHATBOT_SERVICE_URL` environment variable
- **Frontend Service**: Receives requests from the frontend

## Health Checks

The chart includes liveness and readiness probes that check the `/health` endpoint on port 8000.

## Examples

### Basic Installation

```bash
# Install with default values
helm install backend ./helm-charts/backend
```

### Custom Configuration

```bash
# Install with custom replica count and resources
helm install backend ./helm-charts/backend \
  --set replicaCount=2 \
  --set resources.requests.cpu=100m \
  --set resources.requests.memory=128Mi
```

### Development Setup

```bash
# Install with NodePort for local access
helm install backend ./helm-charts/backend \
  --set service.type=NodePort
```

## Troubleshooting

### Check pod status

```bash
kubectl get pods -l app.kubernetes.io/name=backend
```

### View logs

```bash
kubectl logs -l app.kubernetes.io/name=backend
```

### Describe service

```bash
kubectl describe service backend
```

## Support

For issues and questions, please refer to the main project documentation.
