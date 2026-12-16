# Test the browser version of the game on http://localhost:3000
# Usage (from the project folder):  python run_web.py
# Stop it with Ctrl+C.
import os, shutil, socket, subprocess, sys, threading, time, webbrowser

PORT = 3000
project_folder = os.path.dirname(os.path.abspath(__file__))

# Delete the old build so you always see your latest code
shutil.rmtree(os.path.join(project_folder, "build"), ignore_errors=True)

def open_browser_when_ready():
    # Wait until the server is up, then open the game in your browser
    while True:
        try:
            with socket.create_connection(("localhost", PORT), timeout=1):
                break
        except OSError:
            time.sleep(1)
    webbrowser.open(f"http://localhost:{PORT}")

threading.Thread(target=open_browser_when_ready, daemon=True).start()

print(f"Building the game... it will open at http://localhost:{PORT} (Ctrl+C to stop)")
try:
    subprocess.run([sys.executable, "-m", "pygbag", "--port", str(PORT), project_folder])
except KeyboardInterrupt:
    print("Stopped.")
