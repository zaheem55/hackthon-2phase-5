from fastapi import FastAPI, HTTPException
import requests
import json
import os

app = FastAPI()

# Dapr configuration
dapr_port = os.getenv("DAPR_HTTP_PORT", 3500)
dapr_url = f"http://localhost:{dapr_port}/v1.0"

@app.get("/")
def read_root():
    return {"service": "chat-api", "status": "running"}

@app.post("/tasks")
async def create_task(task_data: dict):
    """
    Create a new task and publish an event
    """
    try:
        # Extract task details
        task_id = task_data.get('id', '')
        title = task_data.get('title', '')
        description = task_data.get('description', '')

        if not task_id or not title:
            raise HTTPException(status_code=400, detail="Task ID and title are required")

        # Prepare the task event
        task_event = {
            "id": task_id,
            "title": title,
            "description": description,
            "action": "created",
            "timestamp": str(int(__import__('time').time()))
        }

        # Publish event to Dapr pubsub
        pubsub_url = f"{dapr_url}/publish/kafka-pubsub/task-events"

        response = requests.post(
            pubsub_url,
            headers={"Content-Type": "application/json"},
            data=json.dumps(task_event)
        )

        if response.status_code != 200:
            raise HTTPException(status_code=500, detail=f"Failed to publish event: {response.text}")

        return {
            "message": "Task created and event published successfully",
            "task": task_event
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/tasks/{task_id}")
async def update_task(task_id: str, task_data: dict):
    """
    Update a task and publish an update event
    """
    try:
        # Prepare the task update event
        task_update_event = {
            "id": task_id,
            "title": task_data.get('title', ''),
            "description": task_data.get('description', ''),
            "action": "updated",
            "timestamp": str(int(__import__('time').time()))
        }

        # Publish update event to Dapr pubsub
        pubsub_url = f"{dapr_url}/publish/kafka-pubsub/task-updates"

        response = requests.post(
            pubsub_url,
            headers={"Content-Type": "application/json"},
            data=json.dumps(task_update_event)
        )

        if response.status_code != 200:
            raise HTTPException(status_code=500, detail=f"Failed to publish update event: {response.text}")

        return {
            "message": "Task updated and event published successfully",
            "task": task_update_event
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/tasks/{task_id}")
async def delete_task(task_id: str):
    """
    Delete a task and publish a deletion event
    """
    try:
        # Prepare the task deletion event
        task_delete_event = {
            "id": task_id,
            "action": "deleted",
            "timestamp": str(int(__import__('time').time()))
        }

        # Publish deletion event to Dapr pubsub
        pubsub_url = f"{dapr_url}/publish/kafka-pubsub/task-events"

        response = requests.post(
            pubsub_url,
            headers={"Content-Type": "application/json"},
            data=json.dumps(task_delete_event)
        )

        if response.status_code != 200:
            raise HTTPException(status_code=500, detail=f"Failed to publish deletion event: {response.text}")

        return {
            "message": "Task deleted and event published successfully",
            "task": task_delete_event
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)