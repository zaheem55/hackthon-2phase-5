# Hackathon 2 Phase V – Event-Driven Todo Platform Specification

## Overview
This project implements an event-driven todo platform using Dapr, Kafka, and microservices deployed on Minikube.

## Architecture Components
- **chat-api**: FastAPI service that produces task events
- **notification-service**: Consumer service that handles notifications
- **recurring-task-service**: Consumer service that handles recurring tasks
- **Kafka**: Strimzi-based message broker with topics for task events
- **Dapr**: Sidecar providing pub/sub, state management, and secrets

## Services Specification
1. **chat-api (Producer)**
   - FastAPI application
   - Publishes "task-events" to Kafka via Dapr pub/sub
   - Exposes REST endpoints for task operations

2. **notification-service (Consumer)**
   - Subscribes to "task-events" topic
   - Logs received events for verification
   - Implements basic notification logic

3. **recurring-task-service (Consumer)**
   - Subscribes to "reminders" and "task-updates" topics
   - Prints logical proof of processing
   - Demonstrates event handling

## Kafka Configuration
- Strimzi Kafka cluster
- 1 broker with ephemeral storage
- Topics: task-events, reminders, task-updates

## Dapr Components
- Pub/Sub component (Kafka)
- State management component (in-memory or PostgreSQL mock)
- Secrets component (Kubernetes secrets)

## Deployment Target
- Minikube with Dapr sidecars
- Kubernetes manifests with Dapr annotations
- Helm charts for deployment (optional)

## Success Criteria
- End-to-end event flow verified via kubectl logs
- Events published by chat-api received by consumer services
- Proper Dapr integration demonstrated