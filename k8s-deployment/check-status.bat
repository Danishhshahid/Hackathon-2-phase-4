@echo off
echo.
echo ========================================
echo   Kubernetes Status Check
echo ========================================
echo.

echo [INFO] Checking Minikube status...
k8s-deployment\bin\minikube.exe status
echo.

echo [INFO] Checking pods...
kubectl get pods
echo.

echo [INFO] Checking services...
kubectl get svc
echo.

echo [INFO] Checking Helm releases...
helm list
echo.

echo [INFO] Detailed pod information...
kubectl describe pods
echo.

pause
