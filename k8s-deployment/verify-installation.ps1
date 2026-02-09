# Helm Charts Installation Verification Script
# This script verifies that all Helm charts are installed and running correctly

param(
    [switch]$Detailed,
    [switch]$ShowLogs
)

# Set error action preference
$ErrorActionPreference = "Continue"

# Color output functions
function Write-Success {
    param([string]$Message)
    Write-Host "✅ $Message" -ForegroundColor Green
}

function Write-Info {
    param([string]$Message)
    Write-Host "ℹ️  $Message" -ForegroundColor Cyan
}

function Write-Warning {
    param([string]$Message)
    Write-Host "⚠️  $Message" -ForegroundColor Yellow
}

function Write-Error {
    param([string]$Message)
    Write-Host "❌ $Message" -ForegroundColor Red
}

function Write-Step {
    param([string]$Message)
    Write-Host "`n🔹 $Message" -ForegroundColor Blue
}

# Banner
Write-Host "`n========================================" -ForegroundColor Magenta
Write-Host "  Installation Verification Script" -ForegroundColor Magenta
Write-Host "  Todo Chatbot on Minikube" -ForegroundColor Magenta
Write-Host "========================================`n" -ForegroundColor Magenta

# Initialize verification results
$verificationResults = @{
    HelmReleases = $false
    PodsRunning = $false
    ServicesCreated = $false
    EndpointsAvailable = $false
    OverallSuccess = $false
}

# Check Helm releases
Write-Step "Checking Helm Releases"
try {
    $helmReleases = helm list --output json | ConvertFrom-Json
    
    if ($helmReleases.Count -ge 3) {
        Write-Success "Found $($helmReleases.Count) Helm releases"
        $verificationResults.HelmReleases = $true
        
        foreach ($release in $helmReleases) {
            $status = if ($release.status -eq "deployed") { "✅" } else { "❌" }
            Write-Host "  $status $($release.name) - Status: $($release.status) - Chart: $($release.chart)" -ForegroundColor Gray
        }
    } else {
        Write-Warning "Expected 3 Helm releases, found $($helmReleases.Count)"
        Write-Info "Expected releases: frontend, backend, chatbot"
    }
} catch {
    Write-Error "Failed to check Helm releases: $_"
}

# Check pods
Write-Step "Checking Pod Status"
try {
    $pods = kubectl get pods --output json | ConvertFrom-Json
    
    if ($pods.items.Count -gt 0) {
        $runningPods = ($pods.items | Where-Object { $_.status.phase -eq "Running" }).Count
        $totalPods = $pods.items.Count
        
        Write-Info "Pod Status: $runningPods/$totalPods running"
        
        foreach ($pod in $pods.items) {
            $status = if ($pod.status.phase -eq "Running") { "✅" } else { "❌" }
            $ready = "$($pod.status.containerStatuses[0].ready)/$($pod.spec.containers.Count)"
            Write-Host "  $status $($pod.metadata.name) - Phase: $($pod.status.phase) - Ready: $ready" -ForegroundColor Gray
            
            if ($Detailed -and $pod.status.phase -ne "Running") {
                Write-Host "    Reason: $($pod.status.containerStatuses[0].state.waiting.reason)" -ForegroundColor Yellow
                Write-Host "    Message: $($pod.status.containerStatuses[0].state.waiting.message)" -ForegroundColor Yellow
            }
        }
        
        if ($runningPods -eq $totalPods) {
            Write-Success "All pods are running"
            $verificationResults.PodsRunning = $true
        } else {
            Write-Warning "Not all pods are running"
        }
    } else {
        Write-Warning "No pods found"
    }
} catch {
    Write-Error "Failed to check pod status: $_"
}

# Check services
Write-Step "Checking Service Status"
try {
    $services = kubectl get svc --output json | ConvertFrom-Json
    
    $appServices = $services.items | Where-Object { $_.metadata.name -match "frontend|backend|chatbot" }
    
    if ($appServices.Count -ge 3) {
        Write-Success "Found $($appServices.Count) services"
        $verificationResults.ServicesCreated = $true
        
        foreach ($service in $appServices) {
            $clusterIP = $service.spec.clusterIP
            $port = $service.spec.ports[0].port
            Write-Host "  ✅ $($service.metadata.name) - Type: $($service.spec.type) - ClusterIP: $clusterIP - Port: $port" -ForegroundColor Gray
        }
    } else {
        Write-Warning "Expected 3 services, found $($appServices.Count)"
    }
} catch {
    Write-Error "Failed to check service status: $_"
}

# Check endpoints
Write-Step "Checking Service Endpoints"
try {
    $endpoints = kubectl get endpoints --output json | ConvertFrom-Json
    
    $appEndpoints = $endpoints.items | Where-Object { $_.metadata.name -match "frontend|backend|chatbot" }
    
    if ($appEndpoints.Count -ge 3) {
        $endpointsWithAddresses = ($appEndpoints | Where-Object { $_.subsets.Count -gt 0 -and $_.subsets[0].addresses.Count -gt 0 }).Count
        
        Write-Info "Endpoints Status: $endpointsWithAddresses/$($appEndpoints.Count) have addresses"
        
        foreach ($endpoint in $appEndpoints) {
            $hasAddresses = $endpoint.subsets.Count -gt 0 -and $endpoint.subsets[0].addresses.Count -gt 0
            $status = if ($hasAddresses) { "✅" } else { "❌" }
            $addressCount = if ($hasAddresses) { $endpoint.subsets[0].addresses.Count } else { 0 }
            Write-Host "  $status $($endpoint.metadata.name) - Addresses: $addressCount" -ForegroundColor Gray
        }
        
        if ($endpointsWithAddresses -eq $appEndpoints.Count) {
            Write-Success "All services have endpoints"
            $verificationResults.EndpointsAvailable = $true
        } else {
            Write-Warning "Not all services have endpoints"
        }
    } else {
        Write-Warning "Expected 3 endpoints, found $($appEndpoints.Count)"
    }
} catch {
    Write-Error "Failed to check endpoints: $_"
}

# Check deployments
Write-Step "Checking Deployment Status"
try {
    $deployments = kubectl get deployments --output json | ConvertFrom-Json
    
    if ($deployments.items.Count -gt 0) {
        foreach ($deployment in $deployments.items) {
            $ready = $deployment.status.readyReplicas
            $desired = $deployment.spec.replicas
            $status = if ($ready -eq $desired) { "✅" } else { "❌" }
            Write-Host "  $status $($deployment.metadata.name) - Ready: $ready/$desired" -ForegroundColor Gray
        }
    }
} catch {
    Write-Error "Failed to check deployment status: $_"
}

# Show pod logs if requested
if ($ShowLogs) {
    Write-Step "Pod Logs"
    
    $services = @("frontend", "backend", "chatbot")
    foreach ($service in $services) {
        Write-Info "Logs for $service:"
        try {
            $logs = kubectl logs -l "app.kubernetes.io/name=$service" --tail=20 2>&1
            if ($LASTEXITCODE -eq 0) {
                Write-Host $logs -ForegroundColor Gray
            } else {
                Write-Warning "No logs available for $service"
            }
        } catch {
            Write-Warning "Failed to get logs for $service"
        }
        Write-Host ""
    }
}

# Test service communication (if detailed)
if ($Detailed) {
    Write-Step "Testing Service Communication"
    
    # Test backend health endpoint
    Write-Info "Testing backend health endpoint..."
    try {
        $result = kubectl run test-pod --rm -it --image=curlimages/curl --restart=Never -- curl -s http://backend:8000/health 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Success "Backend health endpoint is accessible"
        } else {
            Write-Warning "Backend health endpoint test failed"
        }
    } catch {
        Write-Warning "Failed to test backend health endpoint"
    }
    
    # Test chatbot health endpoint
    Write-Info "Testing chatbot health endpoint..."
    try {
        $result = kubectl run test-pod --rm -it --image=curlimages/curl --restart=Never -- curl -s http://chatbot:8000/health 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Success "Chatbot health endpoint is accessible"
        } else {
            Write-Warning "Chatbot health endpoint test failed"
        }
    } catch {
        Write-Warning "Failed to test chatbot health endpoint"
    }
}

# Overall verification result
Write-Step "Verification Summary"

$passedChecks = ($verificationResults.Values | Where-Object { $_ -eq $true }).Count
$totalChecks = $verificationResults.Count - 1  # Exclude OverallSuccess

Write-Host "`nVerification Results:" -ForegroundColor Yellow
Write-Host "  Helm Releases: $(if ($verificationResults.HelmReleases) { '✅ PASS' } else { '❌ FAIL' })" -ForegroundColor $(if ($verificationResults.HelmReleases) { 'Green' } else { 'Red' })
Write-Host "  Pods Running: $(if ($verificationResults.PodsRunning) { '✅ PASS' } else { '❌ FAIL' })" -ForegroundColor $(if ($verificationResults.PodsRunning) { 'Green' } else { 'Red' })
Write-Host "  Services Created: $(if ($verificationResults.ServicesCreated) { '✅ PASS' } else { '❌ FAIL' })" -ForegroundColor $(if ($verificationResults.ServicesCreated) { 'Green' } else { 'Red' })
Write-Host "  Endpoints Available: $(if ($verificationResults.EndpointsAvailable) { '✅ PASS' } else { '❌ FAIL' })" -ForegroundColor $(if ($verificationResults.EndpointsAvailable) { 'Green' } else { 'Red' })

Write-Host "`nOverall: $passedChecks/$totalChecks checks passed" -ForegroundColor $(if ($passedChecks -eq $totalChecks) { 'Green' } else { 'Yellow' })

if ($passedChecks -eq $totalChecks) {
    $verificationResults.OverallSuccess = $true
    Write-Success "`nAll verification checks passed! Installation is successful."
} else {
    Write-Warning "`nSome verification checks failed. Review the output above for details."
}

# Recommendations
Write-Step "Recommendations"

if (-not $verificationResults.PodsRunning) {
    Write-Info "To troubleshoot pod issues:"
    Write-Host "  kubectl describe pods" -ForegroundColor Gray
    Write-Host "  kubectl logs <pod-name>" -ForegroundColor Gray
}

if (-not $verificationResults.EndpointsAvailable) {
    Write-Info "To troubleshoot endpoint issues:"
    Write-Host "  kubectl get endpoints" -ForegroundColor Gray
    Write-Host "  kubectl describe svc <service-name>" -ForegroundColor Gray
}

Write-Info "`nTo access the frontend service:"
Write-Host "  kubectl port-forward svc/frontend 3000:3000" -ForegroundColor Gray
Write-Host "  Then access: http://localhost:3000" -ForegroundColor Gray

Write-Host "`n========================================" -ForegroundColor Magenta
Write-Host "  Verification Complete!" -ForegroundColor Magenta
Write-Host "========================================`n" -ForegroundColor Magenta

# Exit with appropriate code
if ($verificationResults.OverallSuccess) {
    exit 0
} else {
    exit 1
}
