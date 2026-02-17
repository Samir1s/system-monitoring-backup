import subprocess
import time
import sys
import os
import signal
import threading

# Configuration
# Force absolute path to avoid relative path issues
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VENV_PYTHON = os.path.join(BASE_DIR, "venv", "Scripts", "python.exe")
import shutil

# Configuration
# Force absolute path to avoid relative path issues
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VENV_PYTHON = os.path.join(BASE_DIR, "venv", "Scripts", "python.exe")

# robustly find npm
# Check common paths explicitly
possible_paths = [
    shutil.which("npm.cmd"),
    shutil.which("npm"),
    r"C:\Program Files\nodejs\npm.cmd",
    r"C:\nvm4w\nodejs\npm.cmd",
    r"C:\Users\senap\AppData\Roaming\npm\npm.cmd"
]

NPM_CMD = None
for p in possible_paths:
    if p and os.path.exists(p):
        NPM_CMD = p
        break

if not NPM_CMD:
    print("⚠️  Warning: 'npm' not found in PATH or common locations. Dashboard might not start.")
    NPM_CMD = "npm" # Fallback hope
else:
    print(f"✅ Found NPM at: {NPM_CMD}")

if not os.path.exists(VENV_PYTHON):
    print(f"❌ Critical Error: Virtual environment python not found at: {VENV_PYTHON}")
    print("   Please run: python -m venv venv")
    sys.exit(1)

processes = []

def stream_output(process, prefix, color):
    """Reads stdout from a process and prints it with a colored prefix."""
    try:
        for line in iter(process.stdout.readline, b''):
            decoded_line = line.decode('utf-8', errors='replace').strip()
            if decoded_line:
                print(f"{color}[{prefix}]{'\033[0m'} {decoded_line}")
    except ValueError:
        pass

def start_service(name, command, cwd, color):
    print(f"🚀 Starting {name}...")
    try:
        # Use shell=True for npm to find the executable easier on Windows
        proc = subprocess.Popen(
            command,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, # Merge stderr into stdout
            shell=False, # We use full path to python, so no shell needed for python
            env=os.environ.copy() # Pass current env (with venv activated ideally, but we force path)
        )
        t = threading.Thread(target=stream_output, args=(proc, name, color))
        t.daemon = True
        t.start()
        processes.append(proc)
        return proc
    except Exception as e:
        print(f"❌ Failed to start {name}: {e}")
        return None

def main():
    # Colors
    C_API = '\033[94m' # Blue
    C_WEB = '\033[92m' # Green
    C_DAT = '\033[95m' # Magenta
    
    # 1. Start API
    # We use the VENV_PYTHON explicitly to avoid "ModuleNotFoundError"
    start_service(
        "API", 
        [VENV_PYTHON, "-m", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"],
        cwd=".",
        color=C_API
    )
    
    # 2. Start Dashboard
    # For npm, we assume it's in path. shell=True needed for .cmd resolution sometimes
    # But subprocess.Popen with shell=True and pipes is tricky.
    # Better to run "npm run dev" via shell
    
    cmd = [NPM_CMD, 'run', 'dev']
    print(f"🚀 Starting DASHBOARD with: {cmd}")
    
    # Ensure node is in PATH for npm to work
    env = os.environ.copy()
    node_dir = os.path.dirname(NPM_CMD)
    if node_dir not in env["PATH"]:
        env["PATH"] = node_dir + os.pathsep + env["PATH"]
        
    try:
        p_web = subprocess.Popen(
            cmd, 
            cwd="src/dashboard", 
            shell=True, # Need shell=True for .cmd execution to work properly with env
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            env=env
        )
        t = threading.Thread(target=stream_output, args=(p_web, "WEB", C_WEB))
        t.daemon = True
        t.start()
        processes.append(p_web)
    except Exception as e:
        print(f"❌ Failed to start DASHBOARD: {e}")

    # Wait for API to warm up (Give it more time to bind ports)
    time.sleep(10)
    
    # 3. Start Data Stream
    start_service(
        "DATA",
        [VENV_PYTHON, "src/ingestion/stream_producer.py"],
        cwd=".",
        color=C_DAT
    )

    print("\n✅ SYSTEM ONLINE. Press Ctrl+C to stop.\n")
    print(f"📊 Dashboard: http://localhost:3000")
    print(f"🧠 API: http://localhost:8000")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down services...")
        for p in processes:
            p.terminate()

if __name__ == "__main__":
    main()
