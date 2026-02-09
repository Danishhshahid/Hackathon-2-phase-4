# Helm Configuration Update Guide

## Overview

This guide documents how to update configuration values for the Todo Chatbot services using Helm. It covers the testing process, update procedures, and best practices for managing configuration changes.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Understanding Helm Values](#understanding-helm-values)
3. [Update Procedures](#update-procedures)
4. [Testing Configuration Updates](#testing-configuration-updates)
5. [Common Configuration Changes](#common-configuration-changes)
6. [Rollback Procedures](#rollback-procedures)
7. [Best Practices](#best-practices)
8. [Troubleshooting](#troubleshooting)

---

## Quick Start

### Run Automated Tests

To test that configuration updates work correctly:

```powershell
# Test all services
.\k8s-deployment\test-helm-updates.ps1

# Test a specific service
.\k8s-deployment\test-helm-updates.ps1 -TestService backend

# Test without rolling back (keep updated configuration)
.\k8s-deployment\test-helm-updates.ps1 -SkipRollback
```

### Update a Service Configuration

```powershell
# Update using command-line values
helm upgrade frontend k8s-deployment/helm-charts/frontend --set replicaCount=2

# Update using a values file
helm upgrade backend k8s-deployment/helm-charts/backend -f my-custom-values.yaml

# Update multiple values
helm upgrade chatbot k8s-deployment/helm-charts/chatbot \
  --set replicaCount=2 \
  --set resources.limits.cpu=500m \
  --set resources.limits.memory=512Mi
```

---

## Understanding Helm Values

### Values Hierarchy

Helm uses a hierarchical approach to values:

1. **Default values** - Defined in `values.yaml` in the chart
2. **Custom values** - Provided via `-f` flag or `--set` flag
3. **Command-line values** - Highest priority, provided via `--set`

### Values File Structure

Each service has a `values.yaml` file with the following structure:

```yaml
# Deployment configuration
replicaCount: 1

# Image configuration
image:
  repository: service-name
  pullPolicy: IfNotPresent
  tag: ""

# Service configuration
service:
  type: ClusterIP
  port: 8000
  targetPort: 8000

# Resource limits
resources:
  limits:
    cpu: 500m
    memory: 512Mi
  requests:
    cpu: 100m
    memory: 128Mi

# Environment variables
env:
  - name: ENV_VAR_NAME
    value: "value"

# Health checks
livenessProbe:
  httpGet:
    path: /health
    port: http
  initialDelaySeconds: 30

readinessProbe:
  httpGet:
    path: /health
    port: http
  initialDelaySeconds: 10

# Autoscaling
autoscaling:
  enabled: false
  minReplicas: 1
  maxReplicas: 5
```

---

## Update Procedures

### Method 1: Using --set Flag

Best for single value updates:

```powershell
# Update replica count
helm upgrade frontend k8s-deployment/helm-charts/frontend --set replicaCount=3

# Update environment variable
helm upgrade backend k8s-deployment/helm-charts/backend \
  --set env[0].name=LOG_LEVEL \
  --set env[0].value=debug

# Update multiple values
helm upgrade chatbot k8s-deployment/helm-charts/chatbot \
  --set replicaCount=2 \
  --set image.tag=v1.2.0
```

### Method 2: Using Custom Values File

Best for multiple value updates:

1. **Create a custom values file**:

```yaml
# custom-values.yaml
replicaCount: 2

resources:
  limits:
    cpu: 500m
    memory: 512Mi
  requests:
    cpu: 100m
    memory: 128Mi

env:
  - name: LOG_LEVEL
    value: debug
  - name: DEBUG
    value: "true"
```

2. **Apply the custom values**:

```powershell
helm upgrade backend k8s-deployment/helm-charts/backend -f custom-values.yaml
```

### Method 3: Combining Methods

You can combine both methods:

```powershell
helm upgrade frontend k8s-deployment/helm-charts/frontend \
  -f custom-values.yaml \
  --set replicaCount=3
```

**Note**: `--set` values override values from the file.

### Waiting for Updates

Always use `--wait` to ensure updates complete successfully:

```powershell
helm upgrade frontend k8s-deployment/helm-charts/frontend \
  --set replicaCount=2 \
  --wait \
  --timeout 5m
```

---

## Testing Configuration Updates

### Automated Testing

The `test-helm-updates.ps1` script performs comprehensive testing:

**What it tests**:
1. ✅ Replica count updates
2. ✅ Environment variable updates
3. ✅ Resource limit updates
4. ✅ Service functionality after updates
5. ✅ Rollback capability

**Test execution**:

```powershell
# Run all tests
.\k8s-deployment\test-helm-updates.ps1

# Test specific service
.\k8s-deployment\test-helm-updates.ps1 -TestService backend

# Skip rollback (keep updated config)
.\k8s-deployment\test-helm-updates.ps1 -SkipRollback

# Skip prerequisites check
.\k8s-deployment\test-helm-updates.ps1 -SkipPrerequisites
```

### Manual Testing

1. **Update the configuration**:
```powershell
helm upgrade frontend k8s-deployment/helm-charts/frontend --set replicaCount=2
```

2. **Verify the update**:
```powershell
# Check deployment
kubectl get deployment frontend

# Check pods
kubectl get pods -l app.kubernetes.io/name=frontend

# Check values
helm get values frontend
```

3. **Test functionality**:
```powershell
# Port forward to the service
kubectl port-forward svc/frontend 3000:3000

# Access in browser: http://localhost:3000
```

4. **Check pod logs**:
```powershell
kubectl logs -l app.kubernetes.io/name=frontend --tail=50
```

---

## Common Configuration Changes

### 1. Scaling Services

**Increase replica count**:
```powershell
helm upgrade frontend k8s-deployment/helm-charts/frontend --set replicaCount=3
```

**Enable autoscaling**:
```powershell
helm upgrade backend k8s-deployment/helm-charts/backend \
  --set autoscaling.enabled=true \
  --set autoscaling.minReplicas=2 \
  --set autoscaling.maxReplicas=5 \
  --set autoscaling.targetCPUUtilizationPercentage=80
```

### 2. Updating Environment Variables

**Single environment variable**:
```powershell
# Create a values file
cat > update-env.yaml << EOF
env:
  - name: LOG_LEVEL
    value: debug
  - name: DEBUG
    value: "true"
EOF

# Apply the update
helm upgrade backend k8s-deployment/helm-charts/backend -f update-env.yaml
```

**For backend service** (common variables):
- `LOG_LEVEL`: info, debug, warning, error
- `DEBUG`: true, false
- `DATABASE_URL`: PostgreSQL connection string
- `JWT_SECRET_KEY`: JWT secret (use secrets in production)
- `CORS_ORIGINS`: Allowed CORS origins
- `CHATBOT_SERVICE_URL`: URL to chatbot service

**For frontend service**:
- `NEXT_PUBLIC_API_URL`: Backend API URL
- `NODE_ENV`: production, development

**For chatbot service**:
- `LOG_LEVEL`: info, debug, warning, error
- `DEBUG`: true, false
- `DATABASE_URL`: PostgreSQL connection string
- `OPENROUTER_API_KEY`: API key for AI service

### 3. Updating Resource Limits

```powershell
# Create a values file
cat > update-resources.yaml << EOF
resources:
  limits:
    cpu: 1000m
    memory: 1Gi
  requests:
    cpu: 250m
    memory: 256Mi
EOF

# Apply the update
helm upgrade backend k8s-deployment/helm-charts/backend -f update-resources.yaml
```

### 4. Updating Image Tags

```powershell
# Update to a specific version
helm upgrade frontend k8s-deployment/helm-charts/frontend --set image.tag=v1.2.0

# Update to latest
helm upgrade frontend k8s-deployment/helm-charts/frontend --set image.tag=latest
```

### 5. Updating Health Check Probes

```powershell
# Create a values file
cat > update-probes.yaml << EOF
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
    path: /health
    port: http
  initialDelaySeconds: 20
  periodSeconds: 10
  timeoutSeconds: 5
  failureThreshold: 3
EOF

# Apply the update
helm upgrade backend k8s-deployment/helm-charts/backend -f update-probes.yaml
```

### 6. Enabling Ingress

```powershell
# Create a values file
cat > enable-ingress.yaml << EOF
ingress:
  enabled: true
  className: nginx
  hosts:
    - host: frontend.local
      paths:
        - path: /
          pathType: Prefix
EOF

# Apply the update
helm upgrade frontend k8s-deployment/helm-charts/frontend -f enable-ingress.yaml
```

---

## Rollback Procedures

### View Release History

```powershell
# View all revisions
helm history frontend

# View specific revision
helm get values frontend --revision 2
```

### Rollback to Previous Version

```powershell
# Rollback to previous revision
helm rollback frontend

# Rollback to specific revision
helm rollback frontend 2

# Rollback with wait
helm rollback frontend --wait --timeout 5m
```

### Rollback All Services

```powershell
# Rollback all services to previous revision
helm rollback frontend
helm rollback backend
helm rollback chatbot
```

---

## Best Practices

### 1. Always Use Version Control

Store your custom values files in version control:

```
k8s-deployment/
├── helm-charts/
│   ├── frontend/
│   ├── backend/
│   └── chatbot/
└── custom-values/
    ├── dev/
    │   ├── frontend-values.yaml
    │   ├── backend-values.yaml
    │   └── chatbot-values.yaml
    └── prod/
        ├── frontend-values.yaml
        ├── backend-values.yaml
        └── chatbot-values.yaml
```

### 2. Test in Development First

Always test configuration changes in a development environment before applying to production.

### 3. Use --wait Flag

Always use `--wait` to ensure updates complete successfully:

```powershell
helm upgrade frontend k8s-deployment/helm-charts/frontend \
  -f custom-values.yaml \
  --wait \
  --timeout 5m
```

### 4. Document Changes

Keep a changelog of configuration updates:

```markdown
## 2024-02-09
- Updated backend replica count to 2
- Increased backend memory limit to 1Gi
- Changed LOG_LEVEL to debug for troubleshooting
```

### 5. Use Secrets for Sensitive Data

Never store sensitive data in values files. Use Kubernetes secrets:

```powershell
# Create a secret
kubectl create secret generic backend-secrets \
  --from-literal=database-url='postgresql://user:pass@host:5432/db' \
  --from-literal=jwt-secret-key='your-secret-key'

# Reference in values file
cat > backend-values.yaml << EOF
secrets:
  enabled: true
  name: backend-secrets
EOF

helm upgrade backend k8s-deployment/helm-charts/backend -f backend-values.yaml
```

### 6. Monitor After Updates

Always monitor services after configuration updates:

```powershell
# Watch pods
kubectl get pods -w

# Check logs
kubectl logs -l app.kubernetes.io/name=backend --tail=100 -f

# Check events
kubectl get events --sort-by='.lastTimestamp'
```

### 7. Validate Before Applying

Use `helm upgrade --dry-run` to validate changes:

```powershell
helm upgrade frontend k8s-deployment/helm-charts/frontend \
  -f custom-values.yaml \
  --dry-run \
  --debug
```

---

## Troubleshooting

### Update Fails

**Problem**: Helm upgrade fails with timeout

**Solution**:
```powershell
# Check pod status
kubectl get pods -l app.kubernetes.io/name=frontend

# Check pod events
kubectl describe pod <pod-name>

# Check pod logs
kubectl logs <pod-name>

# Rollback if needed
helm rollback frontend
```

### Pods Not Starting

**Problem**: Pods are in CrashLoopBackOff or Error state

**Solution**:
```powershell
# Check pod logs
kubectl logs <pod-name>

# Check pod events
kubectl describe pod <pod-name>

# Common issues:
# - Invalid environment variables
# - Resource limits too low
# - Image pull errors
# - Health check failures

# Rollback to working configuration
helm rollback frontend
```

### Configuration Not Applied

**Problem**: Configuration changes don't seem to take effect

**Solution**:
```powershell
# Verify the values were applied
helm get values frontend

# Check the deployment
kubectl get deployment frontend -o yaml

# Force pod restart
kubectl rollout restart deployment/frontend
```

### Service Not Accessible

**Problem**: Service is not accessible after update

**Solution**:
```powershell
# Check service
kubectl get service frontend

# Check endpoints
kubectl get endpoints frontend

# Check if pods are ready
kubectl get pods -l app.kubernetes.io/name=frontend

# Test service connectivity
kubectl run test-pod --rm -it --image=busybox -- wget -O- http://frontend:3000
```

### Rollback Fails

**Problem**: Rollback command fails

**Solution**:
```powershell
# Check release history
helm history frontend

# Try rolling back to a specific revision
helm rollback frontend 1

# If all else fails, reinstall
helm uninstall frontend
helm install frontend k8s-deployment/helm-charts/frontend
```

---

## Verification Checklist

After any configuration update, verify:

- [ ] Helm release status is "deployed"
- [ ] All pods are in "Running" state
- [ ] All pods pass readiness checks
- [ ] Service endpoints are available
- [ ] Application is accessible
- [ ] Logs show no errors
- [ ] Service communication works (if applicable)
- [ ] Performance is acceptable

**Quick verification command**:
```powershell
.\k8s-deployment\verify-installation.ps1 -Detailed
```

---

## Summary

This guide covers:

✅ **Update procedures** - Multiple methods for updating configurations  
✅ **Testing** - Automated and manual testing procedures  
✅ **Common changes** - Examples of typical configuration updates  
✅ **Rollback** - How to revert changes if needed  
✅ **Best practices** - Guidelines for safe configuration management  
✅ **Troubleshooting** - Solutions to common issues  

For more information:
- **Installation Guide**: `k8s-deployment/HELM_INSTALLATION_GUIDE.md`
- **Quick Reference**: `k8s-deployment/QUICK_REFERENCE.md`
- **Main README**: `k8s-deployment/README.md`

---

**Last Updated**: 2024-02-09  
**Task**: T044 - Test configuration updates via Helm values
