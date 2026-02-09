@echo off
REM Helm Charts Installation Script for Todo Chatbot
REM This batch file installs all Helm charts on Minikube

echo.
echo ========================================
echo   Helm Charts Installation Script
echo   Todo Chatbot on Minikube
echo ========================================
echo.

REM Check if Docker is running
echo [INFO] Checking Docker Desktop...
docker version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker Desktop is not running. Please start Docker Desktop and try again.
    pause
    exit /b 1
)
echo [SUCCESS] Docker Desktop is running

REM Get the script directory
set SCRIPT_DIR=%~dp0
set MINIKUBE_PATH=%SCRIPT_DIR%bin\minikube.exe

REM Check if Minikube exists
if not exist "%MINIKUBE_PATH%" (
    echo [ERROR] Minikube not found at: %MINIKUBE_PATH%
    echo [INFO] Please install Minikube or check the path
    pause
    exit /b 1
)

REM Always delete and recreate Minikube to ensure clean state
echo [INFO] Deleting any existing Minikube cluster...
"%MINIKUBE_PATH%" delete >nul 2>&1

echo [INFO] Starting fresh Minikube cluster with 6GB memory...
"%MINIKUBE_PATH%" start --cpus=4 --memory=6144 --driver=docker
if %errorlevel% neq 0 (
    echo [ERROR] Failed to start Minikube
    echo [INFO] Please check:
    echo   1. Docker Desktop has at least 6GB memory allocated
    echo   2. No other Minikube instances are running
    pause
    exit /b 1
)
echo [SUCCESS] Minikube started successfully

REM Check kubectl
echo [INFO] Checking kubectl connectivity...
kubectl cluster-info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] kubectl cannot connect to Kubernetes cluster
    pause
    exit /b 1
)
echo [SUCCESS] kubectl is connected to Kubernetes cluster

REM Check Helm
echo [INFO] Checking Helm installation...
helm version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Helm is not installed
    pause
    exit /b 1
)
echo [SUCCESS] Helm is installed

REM Configure Docker to use Minikube's registry
echo.
echo [INFO] Configuring Docker Environment...
echo [INFO] Setting Docker to use Minikube's Docker daemon...
FOR /f "tokens=*" %%i IN ('"%MINIKUBE_PATH%" -p minikube docker-env --shell cmd') DO %%i
echo [SUCCESS] Docker environment configured for Minikube

REM Build Docker images
echo.
echo [INFO] Building Docker Images...

echo [INFO] Building frontend image...
docker build -t frontend:1.0.0 -t frontend:latest "%SCRIPT_DIR%..\frontend"
if %errorlevel% neq 0 (
    echo [ERROR] Failed to build frontend image
    pause
    exit /b 1
)
echo [SUCCESS] Frontend image built successfully

echo [INFO] Building backend image...
docker build -t backend:1.0.0 -t backend:latest "%SCRIPT_DIR%..\backend"
if %errorlevel% neq 0 (
    echo [ERROR] Failed to build backend image
    pause
    exit /b 1
)
echo [SUCCESS] Backend image built successfully

echo [INFO] Building chatbot image...
if exist "%SCRIPT_DIR%..\chatbot\Dockerfile" (
    docker build -t chatbot:1.0.0 -t chatbot:latest "%SCRIPT_DIR%..\chatbot"
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to build chatbot image
        pause
        exit /b 1
    )
    echo [SUCCESS] Chatbot image built successfully
) else (
    echo [WARNING] Chatbot Dockerfile not found. Using backend image for chatbot.
    docker tag backend:1.0.0 chatbot:1.0.0
    docker tag backend:latest chatbot:latest
    echo [SUCCESS] Tagged backend image as chatbot
)

REM Verify images
echo.
echo [INFO] Verifying Docker Images...
docker images | findstr "frontend backend chatbot"

REM Install Helm charts
echo.
echo [INFO] Installing Helm Charts...

echo [INFO] Installing frontend Helm chart...
helm install frontend "%SCRIPT_DIR%helm-charts\frontend"
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install frontend Helm chart
    pause
    exit /b 1
)
echo [SUCCESS] Frontend Helm chart installed successfully

timeout /t 2 /nobreak >nul

echo [INFO] Installing backend Helm chart...
helm install backend "%SCRIPT_DIR%helm-charts\backend"
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install backend Helm chart
    pause
    exit /b 1
)
echo [SUCCESS] Backend Helm chart installed successfully

timeout /t 2 /nobreak >nul

echo [INFO] Installing chatbot Helm chart...
helm install chatbot "%SCRIPT_DIR%helm-charts\chatbot"
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install chatbot Helm chart
    pause
    exit /b 1
)
echo [SUCCESS] Chatbot Helm chart installed successfully

REM Verify installations
echo.
echo [INFO] Verifying Installations...
echo.
echo [INFO] Helm releases:
helm list
echo.
echo [INFO] Checking pod status:
kubectl get pods
echo.
echo [INFO] Checking service status:
kubectl get svc
echo.
echo [INFO] Checking deployment status:
kubectl get deployments

REM Wait for pods to be ready
echo.
echo [INFO] Waiting for Pods to be Ready...
echo [INFO] This may take a few minutes...
timeout /t 10 /nobreak >nul

kubectl get pods

echo.
echo ========================================
echo   Installation Complete!
echo ========================================
echo.
echo [SUCCESS] All Helm charts have been installed successfully!
echo.
echo [INFO] To access the frontend service:
echo   kubectl port-forward svc/frontend 3000:3000
echo   Then access: http://localhost:3000
echo.
echo [INFO] To check pod status:
echo   kubectl get pods
echo.
echo [INFO] To view logs:
echo   kubectl logs -l app.kubernetes.io/name=frontend
echo   kubectl logs -l app.kubernetes.io/name=backend
echo   kubectl logs -l app.kubernetes.io/name=chatbot
echo.
pause
