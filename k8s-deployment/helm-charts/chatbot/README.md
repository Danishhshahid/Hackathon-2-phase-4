# Chatbot Helm Chart

This Helm chart deploys the Todo Chatbot AI service on a Kubernetes cluster.

## Prerequisites

- Kubernetes 1.19+
- Helm 3.x
- Docker image for the chatbot service built and available

## Installation

### Install the chart

```bash
helm install chatbot ./helm-charts/chatbot
```

### Install with custom values

```bash
helm install chatbot ./helm-charts/chatbot -f custom-values.yaml
```

## Configuration

The following table lists the configurable parameters of the Chatbot chart and their default values.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replicaCount` | Number of replicas | `1` |
| `image.repository` | Image repository | `chatbot` |
| `image.tag` | Image tag | `latest` |
| `image.pullPolicy` | Image pull policy | `IfNotPresent` |
| `service.type` | Kubernetes service type | `ClusterIP` |
| `service.port` | Service port | `8000` |
| `service.targetPort` | Container port | `8000` |
| `ingress.enabled` | Enable ingress | `false` |
| `resources` | CPU/Memory resource requests/limits | `{}` |
| `autoscaling.enabled` | Enable horizontal pod autoscaler | `false` |
| `env` | Environment variables | See values.yaml |

## Uninstallation

```bash
helm uninstall chatbot
```

## Upgrading

```bash
helm upgrade chatbot ./helm-charts/chatbot
```

## Service Communication

The chatbot service is exposed internally via a ClusterIP service on port 8000. Other services in the cluster can communicate with it using:

```
http://chatbot:8000
```

Or using the full DNS name:

```
http://chatbot.<namespace>.svc.cluster.local:8000
```
