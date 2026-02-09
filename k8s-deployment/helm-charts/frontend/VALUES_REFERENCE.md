# Frontend Helm Chart - Values Reference

This document provides a comprehensive reference for all configurable parameters in the frontend Helm chart.

## Table of Contents

- [Image Configuration](#image-configuration)
- [Deployment Configuration](#deployment-configuration)
- [Service Configuration](#service-configuration)
- [Ingress Configuration](#ingress-configuration)
- [Resource Management](#resource-management)
- [Health Checks](#health-checks)
- [Autoscaling](#autoscaling)
- [Security](#security)
- [Environment Variables](#environment-variables)
- [Advanced Configuration](#advanced-configuration)

## Image Configuration

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `image.repository` | Docker image repository | string | `frontend` |
| `image.pullPolicy` | Image pull policy | string | `IfNotPresent` |
| `image.tag` | Image tag (overrides appVersion) | string | `""` |
| `imagePullSecrets` | Image pull secrets for private registries | list | `[]` |

### Example

```yaml
image:
  repository: myregistry.io/frontend
  pullPolicy: Always
  tag: "v2.0.0"

imagePullSecrets:
  - name: my-registry-secret
```

## Deployment Configuration

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `replicaCount` | Number of pod replicas | integer | `1` |
| `nameOverride` | Override the chart name | string | `""` |
| `fullnameOverride` | Override the full resource name | string | `""` |
| `podAnnotations` | Annotations for pods | object | `{}` |
| `podLabels` | Additional labels for pods | object | `{}` |

### Example

```yaml
replicaCount: 3
podAnnotations:
  prometheus.io/scrape: "true"
  prometheus.io/port: "3000"
podLabels:
  environment: production
  team: frontend
```

## Service Configuration

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `service.type` | Kubernetes service type | string | `ClusterIP` |
| `service.port` | Service port | integer | `3000` |
| `service.targetPort` | Container target port | integer | `3000` |

### Example

```yaml
service:
  type: NodePort
  port: 3000
  targetPort: 3000
```

## Ingress Configuration

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `ingress.enabled` | Enable ingress | boolean | `false` |
| `ingress.className` | Ingress class name | string | `""` |
| `ingress.annotations` | Ingress annotations | object | `{}` |
| `ingress.hosts` | Ingress hosts configuration | list | See values.yaml |
| `ingress.tls` | TLS configuration | list | `[]` |

### Example

```yaml
ingress:
  enabled: true
  className: nginx
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
  hosts:
    - host: todo-frontend.example.com
      paths:
        - path: /
          pathType: Prefix
  tls:
    - secretName: frontend-tls
      hosts:
        - todo-frontend.example.com
```

## Resource Management

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `resources.limits.cpu` | CPU limit | string | Not set |
| `resources.limits.memory` | Memory limit | string | Not set |
| `resources.requests.cpu` | CPU request | string | Not set |
| `resources.requests.memory` | Memory request | string | Not set |

### Example

```yaml
resources:
  limits:
    cpu: 200m
    memory: 256Mi
  requests:
    cpu: 100m
    memory: 128Mi
```

## Health Checks

### Liveness Probe

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `livenessProbe.httpGet.path` | HTTP path for liveness check | string | `/` |
| `livenessProbe.httpGet.port` | Port for liveness check | string | `http` |
| `livenessProbe.initialDelaySeconds` | Initial delay before probe starts | integer | `30` |
| `livenessProbe.periodSeconds` | Probe frequency | integer | `10` |
| `livenessProbe.timeoutSeconds` | Probe timeout | integer | `5` |
| `livenessProbe.failureThreshold` | Failures before restart | integer | `3` |

### Readiness Probe

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `readinessProbe.httpGet.path` | HTTP path for readiness check | string | `/` |
| `readinessProbe.httpGet.port` | Port for readiness check | string | `http` |
| `readinessProbe.initialDelaySeconds` | Initial delay before probe starts | integer | `10` |
| `readinessProbe.periodSeconds` | Probe frequency | integer | `5` |
| `readinessProbe.timeoutSeconds` | Probe timeout | integer | `3` |
| `readinessProbe.failureThreshold` | Failures before marking unready | integer | `3` |

### Example

```yaml
livenessProbe:
  httpGet:
    path: /health
    port: http
  initialDelaySeconds: 60
  periodSeconds: 15
  timeoutSeconds: 10
  failureThreshold: 5

readinessProbe:
  httpGet:
    path: /ready
    port: http
  initialDelaySeconds: 20
  periodSeconds: 10
  timeoutSeconds: 5
  failureThreshold: 3
```

## Autoscaling

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `autoscaling.enabled` | Enable HPA | boolean | `false` |
| `autoscaling.minReplicas` | Minimum replicas | integer | `1` |
| `autoscaling.maxReplicas` | Maximum replicas | integer | `5` |
| `autoscaling.targetCPUUtilizationPercentage` | Target CPU % | integer | `80` |
| `autoscaling.targetMemoryUtilizationPercentage` | Target Memory % | integer | Not set |

### Example

```yaml
autoscaling:
  enabled: true
  minReplicas: 2
  maxReplicas: 10
  targetCPUUtilizationPercentage: 70
  targetMemoryUtilizationPercentage: 80
```

## Security

### Service Account

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `serviceAccount.create` | Create service account | boolean | `true` |
| `serviceAccount.automount` | Auto-mount API credentials | boolean | `true` |
| `serviceAccount.annotations` | Service account annotations | object | `{}` |
| `serviceAccount.name` | Service account name | string | `""` |

### Security Contexts

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `podSecurityContext` | Pod-level security context | object | `{}` |
| `securityContext` | Container-level security context | object | `{}` |

### Example

```yaml
serviceAccount:
  create: true
  annotations:
    eks.amazonaws.com/role-arn: arn:aws:iam::123456789:role/frontend-role
  name: frontend-sa

podSecurityContext:
  runAsNonRoot: true
  runAsUser: 1000
  fsGroup: 2000

securityContext:
  capabilities:
    drop:
      - ALL
  readOnlyRootFilesystem: true
  allowPrivilegeEscalation: false
```

## Environment Variables

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `env` | Environment variables list | list | See below |

### Default Environment Variables

```yaml
env:
  - name: NEXT_PUBLIC_API_URL
    value: "http://backend:8000"
  - name: NODE_ENV
    value: "production"
```

### Example with Additional Variables

```yaml
env:
  - name: NEXT_PUBLIC_API_URL
    value: "http://backend:8000"
  - name: NODE_ENV
    value: "production"
  - name: NEXT_PUBLIC_ANALYTICS_ID
    value: "UA-123456-1"
  - name: API_KEY
    valueFrom:
      secretKeyRef:
        name: frontend-secrets
        key: api-key
```

## Advanced Configuration

### Volumes and Volume Mounts

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `volumes` | Additional volumes | list | `[]` |
| `volumeMounts` | Additional volume mounts | list | `[]` |

### Example

```yaml
volumes:
  - name: config
    configMap:
      name: frontend-config
  - name: cache
    emptyDir: {}

volumeMounts:
  - name: config
    mountPath: /app/config
    readOnly: true
  - name: cache
    mountPath: /app/.next/cache
```

### Node Selection

| Parameter | Description | Type | Default |
|-----------|-------------|------|---------|
| `nodeSelector` | Node selector labels | object | `{}` |
| `tolerations` | Pod tolerations | list | `[]` |
| `affinity` | Pod affinity rules | object | `{}` |

### Example

```yaml
nodeSelector:
  disktype: ssd
  environment: production

tolerations:
  - key: "dedicated"
    operator: "Equal"
    value: "frontend"
    effect: "NoSchedule"

affinity:
  podAntiAffinity:
    preferredDuringSchedulingIgnoredDuringExecution:
      - weight: 100
        podAffinityTerm:
          labelSelector:
            matchExpressions:
              - key: app.kubernetes.io/name
                operator: In
                values:
                  - frontend
          topologyKey: kubernetes.io/hostname
```

## Complete Example

Here's a complete example with common production settings:

```yaml
replicaCount: 3

image:
  repository: myregistry.io/frontend
  pullPolicy: Always
  tag: "v2.1.0"

service:
  type: ClusterIP
  port: 3000
  targetPort: 3000

ingress:
  enabled: true
  className: nginx
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
  hosts:
    - host: todo.example.com
      paths:
        - path: /
          pathType: Prefix
  tls:
    - secretName: frontend-tls
      hosts:
        - todo.example.com

resources:
  limits:
    cpu: 200m
    memory: 256Mi
  requests:
    cpu: 100m
    memory: 128Mi

autoscaling:
  enabled: true
  minReplicas: 2
  maxReplicas: 10
  targetCPUUtilizationPercentage: 70

podSecurityContext:
  runAsNonRoot: true
  runAsUser: 1000
  fsGroup: 2000

securityContext:
  capabilities:
    drop:
      - ALL
  readOnlyRootFilesystem: false
  allowPrivilegeEscalation: false

env:
  - name: NEXT_PUBLIC_API_URL
    value: "https://api.example.com"
  - name: NODE_ENV
    value: "production"
  - name: NEXT_PUBLIC_ANALYTICS_ID
    value: "UA-123456-1"

nodeSelector:
  disktype: ssd

podAnnotations:
  prometheus.io/scrape: "true"
  prometheus.io/port: "3000"
```

## Validation

After modifying values, validate your configuration:

```bash
# Lint the chart
helm lint ./k8s-deployment/helm-charts/frontend

# Dry run installation
helm install frontend ./k8s-deployment/helm-charts/frontend --dry-run --debug

# Template rendering
helm template frontend ./k8s-deployment/helm-charts/frontend -f my-values.yaml
```
