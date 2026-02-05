from flask import Flask, request, jsonify
import json
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

@app.route('/dapr/subscribe', methods=['GET'])
def subscribe():
    """
    Dapr subscription endpoint to define which topics this service wants to subscribe to
    """
    subscriptions = [
        {
            "pubsubname": "kafka-pubsub",
            "topic": "task-events",
            "route": "/events/task"
        },
        {
            "pubsubname": "kafka-pubsub",
            "topic": "task-updates",
            "route": "/events/update"
        }
    ]
    return jsonify(subscriptions)

@app.route('/events/task', methods=['POST'])
def handle_task_event():
    """
    Handle incoming task events
    """
    try:
        content = request.get_json()

        logger.info(f"Notification Service received TASK event: {json.dumps(content, indent=2)}")

        # Process the task event (for demo purposes, just log it)
        event_id = content.get('id', 'unknown')
        action = content.get('action', 'unknown')

        logger.info(f"Processing task event - ID: {event_id}, Action: {action}")

        # Send notification logic would go here
        if action == 'created':
            logger.info(f"Sending notification for new task: {event_id}")
        elif action == 'updated':
            logger.info(f"Sending notification for updated task: {event_id}")
        elif action == 'deleted':
            logger.info(f"Sending notification for deleted task: {event_id}")
        else:
            logger.info(f"Unknown action for task: {action}")

        return jsonify({"status": "success", "processed_by": "notification-service", "event_type": "task"})

    except Exception as e:
        logger.error(f"Error processing task event: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/events/update', methods=['POST'])
def handle_task_update():
    """
    Handle incoming task update events
    """
    try:
        content = request.get_json()

        logger.info(f"Notification Service received UPDATE event: {json.dumps(content, indent=2)}")

        # Process the task update event
        event_id = content.get('id', 'unknown')
        action = content.get('action', 'unknown')

        logger.info(f"Processing task update - ID: {event_id}, Action: {action}")

        # Additional notification logic for updates
        logger.info(f"Sending update notification for task: {event_id}")

        return jsonify({"status": "success", "processed_by": "notification-service", "event_type": "update"})

    except Exception as e:
        logger.error(f"Error processing update event: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/')
def health_check():
    """
    Health check endpoint
    """
    return jsonify({"service": "notification-service", "status": "healthy"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=6000, debug=True)