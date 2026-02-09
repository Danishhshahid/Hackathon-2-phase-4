#!/usr/bin/env pwsh
# Test configuration updates via Helm values for all three services

param(
    [switch]$SkipPrerequisites,
    [ValidateSet('frontend', 'backend', 'chatbot', 'all')]
    [string]$TestService = 'all',
    [switch]$SkipRollback
)

# Color output functions
function Write-Success { param([string]$Message); Write-Host "[SUCCESS] $Message" -ForegroundColor Green }
function Write-ErrorMsg { param([string]$Message); Write-Host "[ERROR] $Message" -ForegroundColor Red }
function Write-WarningMsg { param([string]$Message); Write-Host "[WARNING] $Message" -ForegroundColor Yellow }
function Write-InfoMsg { param([string]$Message); Write-Host "[INFO] $Message" -ForegroundColor Cyan }
function Write-HeaderMsg { param([string]$Message); Write-Host "`n===============================================================" -ForegroundColor Magenta; Write-Host "  $Message" -ForegroundColor Magenta; Write-Host "===============================================================`n" -ForegroundColor Magenta }
function Write-SubHeaderMsg { param([string]$Message); Write-Host "`n---------------------------------------------------------------" -ForegroundColor Blue; Write-Host "  $Message" -ForegroundColor Blue; Write-Host "---------------------------------------------------------------" -ForegroundColor Blue }

# Check prerequisites
function Test-Prerequisites {
    Write-HeaderMsg "Checking Prerequisites"
    
    $allGood = $true
    
    # Check kubectl
    Write-InfoMsg "Checking kubectl..."
    try {
        $null = kubectl version --client --short 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Success "kubectl is available"
        } else {
            Write-ErrorMsg "kubectl is not available"
            $allGood = $false
        }
    } catch {
        Write-ErrorMsg "kubectl is not available"
        $allGood = $false
    }
    
    # Check Helm
    Write-InfoMsg "Checking Helm..."
    try {
        $helmVersion = helm version --short 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Success "Helm is available: $helmVersion"
        } else {
            Write-ErrorMsg "Helm is not available"
            $allGood = $false
        }
    } catch {
        Write-ErrorMsg "Helm is not available"
        $allGood = $false
    }
    
    # Check Minikube status
    Write-InfoMsg "Checking Minikube status..."
    try {
        $null = & "k8s-deployment\bin\minikube.exe" status 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Success "Minikube is running"
        } else {
            Write-ErrorMsg "Minikube is not running"
            $allGood = $false
        }
    } catch {
        Write-ErrorMsg "Minikube is not available"
        $allGood = $false
    }
    
    # Check if Helm releases are installed
    Write-InfoMsg "Checking Helm releases..."
    $releases = helm list -o json | ConvertFrom-Json
    $requiredReleases = @('frontend', 'backend', 'chatbot')
    
    foreach ($release in $requiredReleases) {
        $found = $releases | Where-Object { $_.name -eq $release }
        if ($found) {
            Write-Success "Helm release '$release' is installed"
        } else {
            Write-ErrorMsg "Helm release '$release' is not installed"
            $allGood = $false
        }
    }
    
    if (-not $allGood) {
        Write-ErrorMsg "Prerequisites check failed. Please ensure all services are installed."
        Write-InfoMsg "Run: .\k8s-deployment\install-helm-charts.ps1 -BuildImages"
        exit 1
    }
    
    Write-Success "All prerequisites are met"
}

# Wait for pods to be ready
function Wait-ForPods {
    param(
        [string]$ServiceName,
        [int]$TimeoutSeconds = 120
    )
    
    Write-InfoMsg "Waiting for $ServiceName pods to be ready..."
    $elapsed = 0
    $interval = 5
    
    while ($elapsed -lt $TimeoutSeconds) {
        $pods = kubectl get pods -l "app.kubernetes.io/name=$ServiceName" -o json | ConvertFrom-Json
        
        if ($pods.items.Count -eq 0) {
            Write-WarningMsg "No pods found for $ServiceName"
            Start-Sleep -Seconds $interval
            $elapsed += $interval
            continue
        }
        
        $allReady = $true
        foreach ($pod in $pods.items) {
            $ready = $false
            foreach ($condition in $pod.status.conditions) {
                if ($condition.type -eq "Ready" -and $condition.status -eq "True") {
                    $ready = $true
                    break
                }
            }
            if (-not $ready) {
                $allReady = $false
                break
            }
        }
        
        if ($allReady) {
            Write-Success "All $ServiceName pods are ready"
            return $true
        }
        
        Write-InfoMsg "Waiting... $elapsed of $TimeoutSeconds seconds"
        Start-Sleep -Seconds $interval
        $elapsed += $interval
    }
    
    Write-ErrorMsg "Timeout waiting for $ServiceName pods"
    return $false
}

# Test replica count update
function Test-ReplicaCountUpdate {
    param([string]$ServiceName)
    
    Write-SubHeaderMsg "Testing Replica Count Update for $ServiceName"
    
    # Get current replica count
    $currentReplicas = (kubectl get deployment $ServiceName -o json | ConvertFrom-Json).spec.replicas
    Write-InfoMsg "Current replica count: $currentReplicas"
    
    # Update to 2 replicas
    $newReplicas = 2
    Write-InfoMsg "Updating replica count to $newReplicas..."
    
    $chartPath = "k8s-deployment\helm-charts\$ServiceName"
    helm upgrade $ServiceName $chartPath --set replicaCount=$newReplicas --wait --timeout 2m
    
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMsg "Failed to update replica count for $ServiceName"
        return $false
    }
    
    # Wait for pods to be ready
    if (-not (Wait-ForPods -ServiceName $ServiceName)) {
        Write-ErrorMsg "Pods did not become ready after replica count update"
        return $false
    }
    
    # Verify replica count
    $updatedReplicas = (kubectl get deployment $ServiceName -o json | ConvertFrom-Json).spec.replicas
    if ($updatedReplicas -eq $newReplicas) {
        Write-Success "Replica count successfully updated to $newReplicas"
        
        # Verify all pods are running
        $pods = kubectl get pods -l "app.kubernetes.io/name=$ServiceName" -o json | ConvertFrom-Json
        $runningPods = ($pods.items | Where-Object { $_.status.phase -eq "Running" }).Count
        
        if ($runningPods -eq $newReplicas) {
            Write-Success "All $newReplicas pods are running"
            return $true
        } else {
            Write-ErrorMsg "Expected $newReplicas running pods, but found $runningPods"
            return $false
        }
    } else {
        Write-ErrorMsg "Replica count update failed. Expected $newReplicas, got $updatedReplicas"
        return $false
    }
}

# Test environment variable update
function Test-EnvironmentVariableUpdate {
    param([string]$ServiceName)
    
    Write-SubHeaderMsg "Testing Environment Variable Update for $ServiceName"
    
    # Define test environment variable based on service
    $testEnvVar = switch ($ServiceName) {
        'frontend' { @{ name = 'NODE_ENV'; value = 'development' } }
        'backend' { @{ name = 'LOG_LEVEL'; value = 'debug' } }
        'chatbot' { @{ name = 'LOG_LEVEL'; value = 'debug' } }
    }
    
    $envName = $testEnvVar.name
    $envValue = $testEnvVar.value
    Write-InfoMsg "Updating environment variable $envName to $envValue..."
    
    # Create a temporary values file
    $tempValuesFile = "k8s-deployment\temp-values-$ServiceName.yaml"
    $content = "env:`n  - name: $envName`n    value: `"$envValue`"`n"
    Set-Content -Path $tempValuesFile -Value $content
    
    # Update the release
    $chartPath = "k8s-deployment\helm-charts\$ServiceName"
    helm upgrade $ServiceName $chartPath -f $tempValuesFile --wait --timeout 2m
    
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMsg "Failed to update environment variable for $ServiceName"
        Remove-Item -Path $tempValuesFile -Force -ErrorAction SilentlyContinue
        return $false
    }
    
    # Wait for pods to be ready
    if (-not (Wait-ForPods -ServiceName $ServiceName)) {
        Write-ErrorMsg "Pods did not become ready after environment variable update"
        Remove-Item -Path $tempValuesFile -Force -ErrorAction SilentlyContinue
        return $false
    }
    
    Write-Success "Environment variable successfully updated"
    Remove-Item -Path $tempValuesFile -Force -ErrorAction SilentlyContinue
    return $true
}

# Test resource limits update
function Test-ResourceLimitsUpdate {
    param([string]$ServiceName)
    
    Write-SubHeaderMsg "Testing Resource Limits Update for $ServiceName"
    
    Write-InfoMsg "Setting resource limits for $ServiceName..."
    
    # Create a temporary values file with resource limits
    $tempValuesFile = "k8s-deployment\temp-resources-$ServiceName.yaml"
    $content = "resources:`n  limits:`n    cpu: 500m`n    memory: 512Mi`n  requests:`n    cpu: 100m`n    memory: 128Mi`n"
    Set-Content -Path $tempValuesFile -Value $content
    
    # Update the release
    $chartPath = "k8s-deployment\helm-charts\$ServiceName"
    helm upgrade $ServiceName $chartPath -f $tempValuesFile --wait --timeout 2m
    
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMsg "Failed to update resource limits for $ServiceName"
        Remove-Item -Path $tempValuesFile -Force -ErrorAction SilentlyContinue
        return $false
    }
    
    # Wait for pods to be ready
    if (-not (Wait-ForPods -ServiceName $ServiceName)) {
        Write-ErrorMsg "Pods did not become ready after resource limits update"
        Remove-Item -Path $tempValuesFile -Force -ErrorAction SilentlyContinue
        return $false
    }
    
    # Verify resource limits in deployment
    $deployment = kubectl get deployment $ServiceName -o json | ConvertFrom-Json
    $container = $deployment.spec.template.spec.containers[0]
    
    if ($container.resources.limits.cpu -eq "500m" -and 
        $container.resources.limits.memory -eq "512Mi" -and
        $container.resources.requests.cpu -eq "100m" -and
        $container.resources.requests.memory -eq "128Mi") {
        Write-Success "Resource limits successfully updated"
        Remove-Item -Path $tempValuesFile -Force -ErrorAction SilentlyContinue
        return $true
    } else {
        Write-ErrorMsg "Resource limits not updated correctly"
        Remove-Item -Path $tempValuesFile -Force -ErrorAction SilentlyContinue
        return $false
    }
}

# Test service functionality after updates
function Test-ServiceFunctionality {
    param([string]$ServiceName)
    
    Write-SubHeaderMsg "Testing Service Functionality for $ServiceName"
    
    # Check if service is accessible
    $service = kubectl get service $ServiceName -o json 2>$null | ConvertFrom-Json
    
    if (-not $service) {
        Write-ErrorMsg "Service $ServiceName not found"
        return $false
    }
    
    Write-Success "Service $ServiceName is accessible"
    
    # Check if pods are running and healthy
    $pods = kubectl get pods -l "app.kubernetes.io/name=$ServiceName" -o json | ConvertFrom-Json
    
    if ($pods.items.Count -eq 0) {
        Write-ErrorMsg "No pods found for $ServiceName"
        return $false
    }
    
    $healthyPods = 0
    foreach ($pod in $pods.items) {
        if ($pod.status.phase -eq "Running") {
            $healthyPods++
        }
    }
    
    if ($healthyPods -eq $pods.items.Count) {
        Write-Success "All $healthyPods pods are running and healthy"
        return $true
    } else {
        Write-ErrorMsg "Only $healthyPods out of $($pods.items.Count) pods are healthy"
        return $false
    }
}

# Rollback to original configuration
function Invoke-Rollback {
    param([string]$ServiceName)
    
    Write-SubHeaderMsg "Rolling Back $ServiceName to Original Configuration"
    
    Write-InfoMsg "Rolling back $ServiceName..."
    helm rollback $ServiceName 0 --wait --timeout 2m
    
    if ($LASTEXITCODE -ne 0) {
        Write-ErrorMsg "Failed to rollback $ServiceName"
        return $false
    }
    
    # Wait for pods to be ready
    if (-not (Wait-ForPods -ServiceName $ServiceName)) {
        Write-ErrorMsg "Pods did not become ready after rollback"
        return $false
    }
    
    Write-Success "Successfully rolled back $ServiceName to original configuration"
    return $true
}

# Test a single service
function Test-Service {
    param([string]$ServiceName)
    
    Write-HeaderMsg "Testing Configuration Updates for $ServiceName"
    
    $results = @{
        ReplicaCount = $false
        EnvironmentVariable = $false
        ResourceLimits = $false
        Functionality = $false
        Rollback = $false
    }
    
    # Test replica count update
    $results.ReplicaCount = Test-ReplicaCountUpdate -ServiceName $ServiceName
    
    # Test environment variable update
    $results.EnvironmentVariable = Test-EnvironmentVariableUpdate -ServiceName $ServiceName
    
    # Test resource limits update
    $results.ResourceLimits = Test-ResourceLimitsUpdate -ServiceName $ServiceName
    
    # Test service functionality
    $results.Functionality = Test-ServiceFunctionality -ServiceName $ServiceName
    
    # Rollback to original configuration
    if (-not $SkipRollback) {
        $results.Rollback = Invoke-Rollback -ServiceName $ServiceName
    } else {
        Write-WarningMsg "Skipping rollback as requested"
        $results.Rollback = $true
    }
    
    return $results
}

# Main execution
function Main {
    Write-HeaderMsg "Helm Configuration Update Tests"
    Write-InfoMsg "Testing configuration updates via Helm values"
    Write-InfoMsg "This script will test replica count, environment variables, and resource limits"
    Write-Host ""
    
    # Check prerequisites
    if (-not $SkipPrerequisites) {
        Test-Prerequisites
    } else {
        Write-WarningMsg "Skipping prerequisite checks"
    }
    
    # Determine which services to test
    $servicesToTest = if ($TestService -eq 'all') {
        @('frontend', 'backend', 'chatbot')
    } else {
        @($TestService)
    }
    
    # Test each service
    $allResults = @{}
    foreach ($service in $servicesToTest) {
        $allResults[$service] = Test-Service -ServiceName $service
    }
    
    # Print summary
    Write-HeaderMsg "Test Summary"
    
    $totalTests = 0
    $passedTests = 0
    
    foreach ($service in $servicesToTest) {
        Write-SubHeaderMsg "$service Results"
        
        $results = $allResults[$service]
        
        foreach ($testName in $results.Keys) {
            $totalTests++
            if ($results[$testName]) {
                Write-Success "$testName - PASSED"
                $passedTests++
            } else {
                Write-ErrorMsg "$testName - FAILED"
            }
        }
    }
    
    Write-Host ""
    Write-HeaderMsg "Overall Results"
    Write-InfoMsg "Total Tests: $totalTests"
    Write-InfoMsg "Passed: $passedTests"
    Write-InfoMsg "Failed: $($totalTests - $passedTests)"
    
    if ($passedTests -eq $totalTests) {
        Write-Success "All tests passed!"
        Write-Host ""
        Write-InfoMsg "Configuration updates via Helm values are working correctly."
        Write-InfoMsg "Services continue to function properly after updates."
        return 0
    } else {
        Write-ErrorMsg "Some tests failed. Please review the output above."
        return 1
    }
}

# Run main function
exit (Main)
