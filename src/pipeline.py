import os
import time
import requests

# 1. Pipeline Configuration
CVAT_URL = "http://localhost:8080/api"
USERNAME = "admin"            

# SECURE: Fetch the password from the environment instead of hardcoding it
PASSWORD = os.getenv("CVAT_PASSWORD")

IMAGE_PATH = r"C:\Users\tejas\OneDrive\Desktop\climate-data-engine\data\sensor_test.jpg"

def run_mlops_pipeline():
    print("Initializing MLOps Data Pipeline Integration...")
    
    if not PASSWORD:
        print("Error: CVAT_PASSWORD environment variable is not set!")
        print("Please ensure your local environment is configured.")
        return

    if not os.path.exists(IMAGE_PATH):
        print(f"Error: Cannot find your image at: {IMAGE_PATH}")
        return

    session = requests.Session()
    session.auth = (USERNAME, PASSWORD)
    
    try:
        print("Checking for existing project tracking matrix...")
        project_url = f"{CVAT_URL}/projects"
        response = session.get(project_url, params={"name": "Climate-Sensor-Defect-Detection"})
        response.raise_for_status()
        projects = response.json().get("results", [])
        
        if projects:
            project_id = projects[0]["id"]
            print(f"Found existing project workspace. ID: {project_id}")
        else:
            project_data = {
                "name": "Climate-Sensor-Defect-Detection",
                "labels": [
                    {"name": "broken_display", "color": "#ff0000"},
                    {"name": "normal_reading", "color": "#00ff00"}
                ]
            }
            res = session.post(project_url, json=project_data)
            res.raise_for_status()
            project_id = res.json()["id"]
            print(f"Successfully created production workspace. ID: {project_id}")

        task_url = f"{CVAT_URL}/tasks"
        batch_id = int(time.time())
        task_data = {
            "name": f"sensor_anomaly_batch_{batch_id}",
            "project_id": project_id
        }
        res = session.post(task_url, json=task_data)
        res.raise_for_status()
        task_id = res.json()["id"]
        print(f"Provisioned Data Task ID: {task_id}")

        print("Uploading image payload to container file storage...")
        data_url = f"{task_url}/{task_id}/data"
        
        with open(IMAGE_PATH, "rb") as f:
            files = {"client_files[0]": (os.path.basename(IMAGE_PATH), f, "image/png")}
            data = {"image_quality": 70}
            
            res = session.post(data_url, data=data, files=files)
            res.raise_for_status()
            
        print("Payload successfully processed. Annotation job generated!")

    except requests.exceptions.RequestException as e:
        print(f"Network error during pipeline execution: {e}")

if __name__ == "__main__":
    run_mlops_pipeline()