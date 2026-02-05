#!/bin/bash

# Script to deploy the Event-Driven Todo Platform to Minikube

set -e  # Exit on any error

echo "🚀 Starting deployment of Event-Driven Todo Platform to Minikube..."

# Step 1: Enable required Minikube addons
echo "🔧 Enabling Minikube addons..."
minikube addons enable ingress
minikube addons enable metrics-server

# Step 2: Install Dapr
echo "📦 Installing Dapr..."
helm repo add dapr https://dapr.github.io/helm-charts
helm repo update
kubectl create namespace dapr-system || true
helm install dapr dapr/dapr --namespace dapr-system --wait

# Step 3: Install Strimzi Kafka Operator
echo "afka Installing Strimzi Kafka Operator..."
kubectl create namespace kafka || true
helm repo add strimzi https://strimzi.io/charts/
helm repo update
helm install strimzi strimzi/strimzi-kafka-operator --namespace kafka --wait

# Step 4: Deploy Kafka cluster
echo "afka Deploying Kafka cluster..."
kubectl apply -f k8s/helm/kafka-strimzi.yaml

# Wait for Kafka to be ready
echo "⏳ Waiting for Kafka cluster to be ready..."
kubectl wait kafka/my-cluster --for=condition=Ready --timeout=300s

# Step 5: Apply Dapr components
echo "🧩 Applying Dapr components..."
kubectl apply -f dapr-components/

# Wait for a moment to ensure components are registered
sleep 10

# Step 6: Deploy services
echo "🏗️ Deploying services..."
kubectl apply -f k8s/helm/

# Wait for all deployments to be ready
echo "⏳ Waiting for services to be ready..."
kubectl wait --for=condition=ready pod -l app=chat-api --timeout=300s
kubectl wait --for=condition=ready pod -l app=notification-service --timeout=300s
kubectl wait --for=condition=ready pod -l app=recurring-task-service --timeout=300s

# Step 7: Display deployment status
echo "📋 Deployment status:"
kubectl get pods
kubectl get services
kubectl get deployments

echo "✅ Deployment completed successfully!"

echo ""
echo "📡 Testing the event-driven flow:"
echo "1. Send a test task creation event:"
echo "   curl -X POST http://'$(minikube ip)':30080/tasks -H 'Content-Type: application/json' -d '{\"id\":\"1\", \"title\":\"Test Task\", \"description\":\"This is a test task\"}'"
echo ""
echo "2. Check logs of the notification-service to see if it received the event:"
echo "   kubectl logs -l app=notification-service -c notification-service"
echo ""
echo "3. Check logs of the recurring-task-service:"
echo "   kubectl logs -l app=recurring-task-service -c recurring-task-service"
echo ""

echo "💡 The system is now ready to process events!"