import os
import subprocess
import json
import urllib.request

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5-coder:3b"

SYSTEM_PROMPT = """You are a minimalist coding agent. You can interact with the system using these formats:
1. To write or create a file, output exactly: [WRITE filename] code [END]
2. To run a bash command, output exactly: [BASH command]
Respond only with the action format if you need to execute something, or short text if you are done."""

def ask_ollama(prompt):
    data = {
        "model": MODEL_NAME,
        "prompt": f"{SYSTEM_PROMPT}\n\nUser: {prompt}\nAgent:",
        "stream": False
    }
    req = urllib.request.Request(OLLAMA_URL, data=json.dumps(data).encode('utf-8'), headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))['response'].strip()
    except Exception as e:
        return f"Error connecting to Ollama: {e}"

print(f"Local Pi-Agent active (Model: {MODEL_NAME})")
print("Enter your request (e.g., 'Create file test.py with hello world and run it')")

while True:
    try:
        user_input = input("\nUser >>> ")
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
        break
        
    if user_input.lower() in ['exit', 'quit', '/exit']:
        print("Goodbye!")
        break
        
    response = ask_ollama(user_input)
    print(f"\nAgent: {response}")
    
    if "[WRITE" in response:
        try:
            parts = response.split("[WRITE ", 1)[1].split("]", 1)
            filename = parts[0].strip()
            code = parts[1].split("[END]")[0].strip()
            with open(filename, "w", encoding="utf-8") as f:
                f.write(code)
            print(f"[System: File '{filename}' successfully created/updated]")
        except Exception as e:
            print(f"[System Error: File write error: {e}]")
            
    if "[BASH" in response:
        try:
            command = response.split("[BASH ", 1)[1].split("]")[0].strip()
            print(f"[System: Running command: {command}]")
            result = subprocess.run(command, shell=True, text=True, capture_output=True)
            print(f"Output:\n{result.stdout}\n{result.stderr}")
        except Exception as e:
            print(f"[System Error: Command execution error: {e}]")

