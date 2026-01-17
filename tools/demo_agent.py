"""Demo Agent - Visual verification of generated code using Playwright."""
import os
import signal
import subprocess
import time
import socket
from pathlib import Path
from typing import Optional
from playwright.sync_api import sync_playwright

class DemoAgent:
    """Orchestrates headless browser verification of prototypes."""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.process: Optional[subprocess.Popen] = None
        self.port: Optional[int] = None

    def _find_free_port(self) -> int:
        """Find an available port on localhost."""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('', 0))
            return s.getsockname()[1]

    def start_dev_server(self) -> int:
        """Start the Vite dev server."""
        self.port = self._find_free_port()
        print(f"📡 Starting dev server on port {self.port}...")
        
        # We use --port to ensure Vite uses our found free port
        # We also use --strictPort to fail if the port is taken
        self.process = subprocess.Popen(
            ["npm", "run", "dev", "--", "--port", str(self.port), "--strictPort"],
            cwd=self.project_path,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            preexec_fn=os.setsid  # Create a process group to kill children easily on Unix
        )
        
        # Wait for "ready" signal in logs or timeout
        start_time = time.time()
        timeout = 30 # seconds
        
        while time.time() - start_time < timeout:
            # Quick check if server is responsive on the port
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                if s.connect_ex(('localhost', self.port)) == 0:
                    print(f"✅ Dev server is up at http://localhost:{self.port}")
                    # Give it a tiny bit more time to finish hydration
                    time.sleep(2)
                    return self.port
            time.sleep(1)
            
        raise TimeoutError(f"Vite dev server failed to start on port {self.port} within {timeout}s")

    def capture_screenshot(self, route: str, output_path: str) -> Path:
        """Navigate to a route and take a high-def screenshot."""
        if not self.port:
            raise RuntimeError("Server not started. Call start_dev_server() first.")
            
        url = f"http://localhost:{self.port}{route}"
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"📸 Capturing screenshot of {url}...")
        
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={'width': 1280, 'height': 800})
            page.goto(url, wait_until="networkidle")
            # Wait for any potential animations
            time.sleep(1)
            page.screenshot(path=str(output_file), full_page=True)
            browser.close()
            
        return output_file

    def stop_dev_server(self):
        """Cleanly shut down the dev server."""
        if self.process:
            print(f"🛑 Stopping dev server on port {self.port}...")
            try:
                # Kill the entire process group
                os.killpg(os.getpgid(self.process.pid), signal.SIGTERM)
                self.process.wait(timeout=5)
            except Exception as e:
                print(f"⚠️ Error stopping process: {e}")
                self.process.kill()
            self.process = None
            self.port = None

def verify_epic_ui(project_path: str, route: str, epic_id: str) -> Path:
    """Helper function for the Orchestrator to verify an epic visually."""
    demo = DemoAgent(project_path)
    screenshot_path = Path(project_path) / ".antigravity" / "screenshots" / f"{epic_id}_live.png"
    
    try:
        demo.start_dev_server()
        demo.capture_screenshot(route, str(screenshot_path))
    finally:
        demo.stop_dev_server()
        
    return screenshot_path
