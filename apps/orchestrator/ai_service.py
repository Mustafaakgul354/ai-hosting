import json
import os
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def analyze_code_and_get_plan(file_structure: str) -> dict:
    """
    Analyzes the file structure and returns a deployment plan.
    In a real scenario, we would send file contents too.
    """
    prompt = f"""
    Analyze this project structure and provide a deployment plan in JSON format.
    Project Structure:
    {file_structure}
    
    Return JSON with keys:
    - runtime: e.g., "node:18", "python:3.10"
    - install_cmd: e.g., "npm install"
    - build_cmd: e.g., "npm run build"
    - start_cmd: e.g., "npm start"
    - port: e.g., 3000
    """
    
    try:
        # For MVP, if no API key is set, return a mock plan for Next.js
        if not os.getenv("OPENAI_API_KEY"):
            return {
                "runtime": "node:18",
                "install_cmd": "npm install",
                "build_cmd": "npm run build",
                "start_cmd": "npm start",
                "port": 3000
            }

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a DevOps expert. Output only valid JSON."},
                {"role": "user", "content": prompt}
            ]
        )
        content = response.choices[0].message.content
        # Simple cleanup if markdown is returned
        content = content.replace("```json", "").replace("```", "")
        return json.loads(content)
    except Exception as e:
        print(f"AI Error: {e}")
        # Fallback mock
        return {
            "runtime": "node:18",
            "install_cmd": "npm install",
            "build_cmd": "npm run build",
            "start_cmd": "npm start",
            "port": 3000
        }

