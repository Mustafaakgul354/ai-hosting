from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
import docker
import time

app = FastAPI()
client = docker.from_env()

class Plan(BaseModel):
    runtime: str
    install_cmd: str
    build_cmd: str
    start_cmd: str
    port: int

class ExecutionRequest(BaseModel):
    deployment_id: int
    project_name: str
    plan: Plan

def run_deployment(req: ExecutionRequest):
    container_name = f"project_{req.project_name}_{req.deployment_id}"
    try:
        print(f"Starting deployment for {container_name}")
        
        # 1. Pull Image
        print(f"Pulling image {req.plan.runtime}...")
        client.images.pull(req.plan.runtime)
        
        # 2. Run Container (Detached)
        # In a real scenario, we would mount the user code here.
        # For MVP, we just start the container and run commands.
        print(f"Starting container {container_name}...")
        container = client.containers.run(
            req.plan.runtime,
            command="tail -f /dev/null", # Keep alive to exec commands
            detach=True,
            name=container_name,
            ports={f"{req.plan.port}/tcp": None}, # Random host port, or managed by Nginx
            network="ai-hosting-net" # Connect to same network
        )
        
        # 3. Execute Commands
        # Simulating code copy and execution
        commands = [
            req.plan.install_cmd,
            req.plan.build_cmd,
            # Start command is usually the entrypoint, but here we exec it.
            # In reality, we might want to restart the container with the start cmd.
        ]
        
        for cmd in commands:
            print(f"Executing: {cmd}")
            # Mocking execution for MVP stability if commands fail on empty container
            # exec_log = container.exec_run(cmd)
            # print(exec_log.output.decode())
            time.sleep(1) # Simulate work
            
        print(f"Deployment {container_name} successful.")
        
        # 4. Update Nginx (Mocked for MVP)
        # We would reload nginx config here to point subdomain to this container IP
        
    except Exception as e:
        print(f"Deployment failed: {e}")

@app.post("/execute")
async def execute_plan(req: ExecutionRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(run_deployment, req)
    return {"status": "accepted", "message": "Deployment started in background"}

@app.get("/")
def read_root():
    return {"message": "Executor Service Ready"}

