# Helm Charts Installation Script for Todo Chatbot
# This script automates the installation of all Helm charts on Minikube

param(
    [switch]$SkipPrerequisiteCheck,
    [switch]$BuildImages,
    [switch]$Verbose
)

# Set error action preference
$ErrorActionPreference = "Stop"

# Color output functions
function Write-SuccessMsg {
    param([string]$Message)
    Write-Host "✅ $Message" -ForegroundColor Green
}

function Write-InfoMsg {
    param([string]$Message)
    Write-Host "ℹ️  $Message" -ForegroundColor Cyan
}

function Write-WarningMsg {
    param([string]$Message)
    Write-Host "⚠️  $Message" -ForegroundColor Yellow
}

function Write-ErrorMsg {
    param([string]$Message)
    Write-Host "❌ $Message" -ForegroundColor Red
}

function Write-StepMsg {
    param([string]$Message)
    Write-Host "`n🔹 $Message" -ForegroundColor Blue
}

# Banner
Write-Host "`n========================================" -ForegroundColor Magenta
Write-Host "  Helm Charts Installation Script" -ForegroundColor Magenta
Write-Host "  Todo Chatbot on Minikube" -ForegroundColor Magenta
Write-Host "========================================`n" -ForegroundColor Magenta

# Check prerequisites
if (-not $SkipPrerequisiteCheck) {
    Write-StepMsg "Checking Prerequisites"
    
    # Check Docker
    Write-InfoMsg "Checking Docker Desktop..."
    try {
        $dockerVersion = docker version 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-SuccessMsg "Docker Desktop is running"
        } else {
            Write-ErrorMsg "Docker Desktop is not running. Please start Docker Desktop and try again."
            exit 1
        }
    } catch {
        Write-ErrorMsg "Docker is not installed or not in PATH"
        exit 1
    }
    
    # Check Minikube
    Write-InfoMsg "Checking Minikube status..."
    try {
        $minikubeStatus = & .\k8s-deployment\bin\minikube.exe status 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-SuccessMsg "Minikube is running"
        } else {
            Write-WarningMsg "Minikube is not running. Starting Minikube..."
            & .\k8s-deployment\bin\minikube.exe start --cpus=4 --memory=8192
            if ($LASTEXITCODE -eq 0) {
                Write-SuccessMsg "Minikube started successfully"
            } else {
                Write-ErrorMsg "Failed to start Minikube"
                exit 1
            }
        }
    } catch {
        Write-ErrorMsg "Minikube is not available"
        exit 1
    }
    
    # Check kubectl
    Write-InfoMsg "Checking kubectl connectivity..."
    try {
        $clusterInfo = kubectl cluster-info 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-SuccessMsg "kubectl is connected to Kubernetes cluster"
        } else {
            Write-ErrorMsg "kubectl cannot connect to Kubernetes cluster"
            exit 1
        }
    } catch {
        Write-ErrorMsg "kubectl is not installed or not in PATH"
        exit 1
    }
    
    # Check Helm
    Write-InfoMsg "Checking Helm installation..."
    try {
        $helmVersion = helm version 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-SuccessMsg "Helm is installed"
        } else {
            Write-ErrorMsg "Helm is not installed"
            exit 1
        }
    } catch {
        Write-ErrorMsg "Helm is not installed or not in PATH"
        exit 1
    }
    
    # Verify context is minikube
    Write-InfoMsg "Verifying kubectl context..."
    $currentContext = kubectl config current-context
    if ($currentContext -eq "minikube") {
        Write-SuccessMsg "kubectl context is set to minikube"
    } else {
        Write-WarningMsg "kubectl context is not set to minikube (current: $currentContext)"
        Write-InfoMsg "Switching to minikube context..."
        kubectl config use-context minikube
        if ($LASTEXITCODE -eq 0) {
            Write-SuccessMsg "Switched to minikube context"
        } else {
            Write-ErrorMsg "Failed to switch to minikube context"
            exit 1
        }
    }
}

# Configure Docker to use Minikube's registry
Write-StepMsg "Configuring Docker Environment"
Write-InfoMsg "Setting Docker to use Minikube's Docker daemon..."
try {
    & .\k8s-deployment\bin\minikube.exe -p minikube docker-env --shell powershell | Invoke-Expression
    Write-SuccessMsg "Docker environment configured for Minikube"
} catch {
    Write-ErrorMsg "Failed to configure Docker environment"
    exit 1
}

# Build Docker images if requested
if ($BuildImages) {
    Write-StepMsg "Building Docker Images"
    
    # Build frontend image
    Write-InfoMsg "Building frontend image..."
    docker build -t frontend:latest ./frontend
    if ($LASTEXITCODE -eq 0) {
        Write-SuccessMsg "Frontend image built successfully"
    } else {
        Write-ErrorMsg "Failed to build frontend image"
        exit 1
    }
    
    # Build backend image
    Write-InfoMsg "Building backend image..."
    docker build -t backend:latest ./backend
    if ($LASTEXITCODE -eq 0) {
        Write-SuccessMsg "Backend image built successfully"
    } else {
        Write-ErrorMsg "Failed to build backend image"
        exit 1
    }
    
    # Build chatbot image (if separate from backend)
    # Note: Adjust this if chatbot is part of backend
    Write-InfoMsg "Building chatbot image..."
    if (Test-Path "./chatbot/Dockerfile") {
        docker build -t chatbot:latest ./chatbot
        if ($LASTEXITCODE -eq 0) {
            Write-SuccessMsg "Chatbot image built successfully"
        } else {
            Write-ErrorMsg "Failed to build chatbot image"
            exit 1
        }
    } else {
        Write-WarningMsg "Chatbot Dockerfile not found. Using backend image for chatbot."
        docker tag backend:latest chatbot:latest
        Write-SuccessMsg "Tagged backend image as chatbot"
    }
}

# Check if images are available
Write-StepMsg "Verifying Docker Images"
$images = docker images --format "{{.Repository}}:{{.Tag}}" | Select-String -Pattern "frontend|backend|chatbot"
if ($images) {
    Write-SuccessMsg "Docker images found:"
    $images | ForEach-Object { Write-Host "  - $_" -ForegroundColor Gray }
} else {
    Write-WarningMsg "No Docker images found. You may need to build them first."
    Write-InfoMsg "Run this script with -BuildImages flag to build images automatically."
}

# Install Helm charts
Write-StepMsg "Installing Helm Charts"

# Install frontend chart
Write-InfoMsg "Installing frontend Helm chart..."
try {
    helm install frontend ./k8s-deployment/helm-charts/frontend
    if ($LASTEXITCODE -eq 0) {
        Write-SuccessMsg "Frontend Helm chart installed successfully"
    } else {
        Write-ErrorMsg "Failed to install frontend Helm chart"
        exit 1
    }
} catch {
    Write-ErrorMsg "Error installing frontend Helm chart: $_"
    exit 1
}

# Wait a moment for frontend to start
Start-Sleep -Seconds 2

# Install backend chart
Write-InfoMsg "Installing backend Helm chart..."
try {
    helm install backend ./k8s-deployment/helm-charts/backend
    if ($LASTEXITCODE -eq 0) {
        Write-SuccessMsg "Backend Helm chart installed successfully"
    } else {
        Write-ErrorMsg "Failed to install backend Helm chart"
        exit 1
    }
} catch {
    Write-ErrorMsg "Error installing backend Helm chart: $_"
    exit 1
}

# Wait a moment for backend to start
Start-Sleep -Seconds 2

# Install chatbot chart
Write-InfoMsg "Installing chatbot Helm chart..."
try {
    helm install chatbot ./k8s-deployment/helm-charts/chatbot
    if ($LASTEXITCODE -eq 0) {
        Write-SuccessMsg "Chatbot Helm chart installed successfully"
    } else {
        Write-ErrorMsg "Failed to install chatbot Helm chart"
        exit 1
    }
} catch {
    Write-ErrorMsg "Error installing chatbot Helm chart: $_"
    exit 1
}

# Verify installations
Write-StepMsg "Verifying Installations"

# List Helm releases
Write-InfoMsg "Helm releases:"
helm list
Write-Host ""

# Check pods
Write-InfoMsg "Checking pod status..."
kubectl get pods
Write-Host ""

# Check services
Write-InfoMsg "Checking service status..."
kubectl get svc
Write-Host ""

# Check deployments
Write-InfoMsg "Checking deployment status..."
kubectl get deployments
Write-Host ""

# Wait for pods to be ready
Write-StepMsg "Waiting for Pods to be Ready"
Write-InfoMsg "This may take a few minutes..."

$maxWaitTime = 300  # 5 minutes
$waitInterval = 10  # 10 seconds
$elapsedTime = 0

while ($elapsedTime -lt $maxWaitTime) {
    $notReadyPods = kubectl get pods --no-headers | Where-Object { $_ -notmatch "Running" -and $_ -notmatch "Completed" }
    
    if (-not $notReadyPods) {
        Write-SuccessMsg "All pods are running!"
        break
    }
    
    Write-InfoMsg "Waiting for pods to be ready... ($elapsedTime/$maxWaitTime seconds)"
    Start-Sleep -Seconds $waitInterval
    $elapsedTime += $waitInterval
}

if ($elapsedTime -ge $maxWaitTime) {
    Write-WarningMsg "Timeout waiting for pods to be ready. Some pods may still be starting."
}

# Final status check
Write-StepMsg "Final Status Check"

# Get pod status
$pods = kubectl get pods --no-headers
$runningPods = ($pods | Where-Object { $_ -match "Running" }).Count
$totalPods = ($pods | Measure-Object).Count

Write-InfoMsg "Pod Status: $runningPods/$totalPods running"

if ($runningPods -eq $totalPods) {
    Write-SuccessMsg "All pods are running successfully!"
} else {
    Write-WarningMsg "Some pods are not running yet. Check status with: kubectl get pods"
}

# Display access information
Write-StepMsg "Access Information"
Write-InfoMsg "To access the frontend service, use one of the following methods:"
Write-Host ""
Write-Host "  Method 1: Port Forwarding" -ForegroundColor Yellow
Write-Host "    kubectl port-forward svc/frontend 3000:3000" -ForegroundColor Gray
Write-Host "    Then access: http://localhost:3000" -ForegroundColor Gray
Write-Host ""
Write-Host "  Method 2: Minikube Service" -ForegroundColor Yellow
Write-Host "    .\k8s-deployment\bin\minikube.exe service frontend" -ForegroundColor Gray
Write-Host ""

# Display useful commands
Write-StepMsg "Useful Commands"
Write-Host "  View pod logs:" -ForegroundColor Yellow
Write-Host "    kubectl logs -l app.kubernetes.io/name=frontend" -ForegroundColor Gray
Write-Host "    kubectl logs -l app.kubernetes.io/name=backend" -ForegroundColor Gray
Write-Host "    kubectl logs -l app.kubernetes.io/name=chatbot" -ForegroundColor Gray
Write-Host ""
Write-Host "  Check pod status:" -ForegroundColor Yellow
Write-Host "    kubectl get pods" -ForegroundColor Gray
Write-Host ""
Write-Host "  Check service status:" -ForegroundColor Yellow
Write-Host "    kubectl get svc" -ForegroundColor Gray
Write-Host ""
Write-Host "  Uninstall charts:" -ForegroundColor Yellow
Write-Host "    helm uninstall frontend backend chatbot" -ForegroundColor Gray
Write-Host ""

# Summary
Write-Host "`n========================================" -ForegroundColor Magenta
Write-Host "  Installation Complete!" -ForegroundColor Magenta
Write-Host "========================================`n" -ForegroundColor Magenta

Write-SuccessMsg "All Helm charts have been installed successfully!"
Write-InfoMsg "Check the status with: kubectl get pods"
Write-InfoMsg "View logs with: kubectl logs <pod-name>"
Write-InfoMsg "Access frontend with: kubectl port-forward svc/frontend 3000:3000"

exit 0

