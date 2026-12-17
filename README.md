# Kubernetes & Helm Homework - AFCJWT

Two-tier web application deployed on Kubernetes with Nginx frontend, Python Flask backend, automated load generator, Horizontal Pod Autoscaler (HPA), and a Helm chart (AFCJWTHW).

## 1. Application Overview
- **Nginx Frontend** (nginx:alpine): Serves the HTML UI and reverse-proxies /api/ and /health requests to the Python backend. Exposed via NodePort (31245).
- **Python Backend** (pbalint06/afcjwt-python-homework:1.0): Flask API with /api/message, /api/info, /api/compute?seconds=N, and /health endpoints. Exposed internally via ClusterIP (5055 -> 5000).
- **Load Generator**: Reuses the same Python Docker image with APP_MODE=load-generator to generate concurrent CPU load against /api/compute.
- **HPA (python-hpa)**: Automatically scales python-backend between 2 and 5 replicas targeting 50% CPU utilization.

## 2. Architecture
Browser / Client -> Nginx Frontend (NodePort:31245) -> Python Backend Service (ClusterIP:5055) -> Python Pods (2-5)
Load Generator (1 replica) -> Python Backend Service (ClusterIP:5055) -> Python Pods (2-5)

## 3. Docker Image Creation
cd python-app
docker build -t pbalint06/afcjwt-python-homework:1.0 .
docker push pbalint06/afcjwt-python-homework:1.0

## 4. Kubernetes Deployment
Raw manifests are located in k8s/:
kubectl apply -f k8s/ -n afcjwt

## 5. Load Generation
Controlled via load-generator-config ConfigMap (BACKEND_URL, REQUEST_INTERVAL, COMPUTE_DURATION, CONCURRENT_REQUESTS).
After updating the ConfigMap, restart the deployment:
kubectl rollout restart deployment/python-load-generator -n afcjwt

## 6. Resource Management
All three deployments specify CPU and memory requests and limits:
- python-backend: CPU 100m/500m, Memory 128Mi/256Mi
- nginx-frontend: CPU 50m/250m, Memory 64Mi/128Mi
- python-load-generator: CPU 50m/200m, Memory 64Mi/128Mi

## 7. Horizontal Pod Autoscaling (HPA)
- Under load, CPU utilization exceeded 50% (e.g. 1382%/50% and 363%/50%) and python-backend scaled automatically up to 5 replicas.
- Stopping the load generator lowered CPU utilization to 10%/50%.

## 8. Fault Tolerance
Deleting running python-backend and nginx-frontend pods triggered automatic recreation by Kubernetes Deployments without breaking the application.

## 9. Helm Deployment (deploy.sh)
- Install / Upgrade: ./deploy.sh
- Inspect: helm list -n afcjwt and helm status webapp -n afcjwt
- Uninstall: helm uninstall webapp -n afcjwt

## 10. Test Results
Screenshots verifying service communication, load balancing (multiple hostnames), HPA scaling, fault tolerance, Helm installation (REVISION: 1), and Helm upgrade (REVISION: 2, REQUEST_INTERVAL: "2") are included in the repository.
