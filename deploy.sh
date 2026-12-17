#!/bin/bash
set -e

NAMESPACE="afcjwt"
RELEASE_NAME="webapp"
CHART_PATH="./helm/webapp"

echo "1. Ensuring namespace $NAMESPACE exists..."
kubectl create namespace $NAMESPACE --dry-run=client -o yaml | kubectl apply -f -

echo "2. Creating/Updating Nginx ConfigMap..."
kubectl create configmap nginx-config \
  --from-file=default.conf=./nginx/nginx.conf \
  --from-file=index.html=./nginx/index.html \
  -n $NAMESPACE --dry-run=client -o yaml | kubectl apply -f -

echo "3. Deploying Helm chart..."
helm upgrade --install $RELEASE_NAME $CHART_PATH -n $NAMESPACE

echo "4. Done! Current status:"
kubectl get all,hpa -n $NAMESPACE
