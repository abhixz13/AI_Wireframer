"""Demo Agent - Visual verification of generated code using Playwright."""
import os
import signal
import subprocess
import time
import socket
from pathlib import Path
from typing import Optional, List, Dict
from playwright.sync_api import sync_playwright
from agents.autonomous.sentinel import SentinelRegistry

class DemoDiagnostic(Dict):
    """Container for screenshot path and any detected errors."""
    screenshot: Path
    console_logs: List[str]
    page_errors: List[str]
    is_blank: bool

class DemoAgent:
    """Orchestrates headless browser verification of prototypes."""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.process: Optional[subprocess.Popen] = None
        self.port: Optional[int] = None
        self.monitor = None

    def _find_free_port(self) -> int:
        """Find an available port on localhost."""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('', 0))
            return s.getsockname()[1]

    def start_dev_server(self) -> int:
        """Start the Vite dev server with Sentinel monitoring."""
        self.port = self._find_free_port()
        print(f"📡 Starting Sentinel-monitored server on port {self.port}...")
        
        # Use the Sentinel Registry to start monitoring
        self.monitor = SentinelRegistry.start_monitoring(self.project_path, self.port)
        
        # Wait for "ready" signal in logs or timeout
        start_time = time.time()
        timeout = 30 # seconds
        
        while time.time() - start_time < timeout:
            # Check Sentinel for early crash - only FATAL ones or parsed errors
            recent_errors = [e for e in SentinelRegistry.get_latest_errors() if e.parsed_error]
            if recent_errors:
                raise RuntimeError(f"Build crashed with parsed error: {recent_errors[0].parsed_error['type']}")

            # Use 127.0.0.1 explicitly to avoid IPv6 localhost resolution issues
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1.0)
                if s.connect_ex(('127.0.0.1', self.port)) == 0:
                    print(f"✅ Dev server is up at http://127.0.0.1:{self.port}")
                    time.sleep(2)
                    return self.port
            time.sleep(1)
            
        raise TimeoutError(f"Vite dev server failed to start on port {self.port} within {timeout}s")

    def capture_screenshot(self, route: str, output_path: str) -> DemoDiagnostic:
        """Navigate to a route and take a high-def screenshot with diagnostics."""
        if not self.port:
            raise RuntimeError("Server not started. Call start_dev_server() first.")
            
        url = f"http://localhost:{self.port}{route}"
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        print(f"📸 Capturing screenshot of {url}...")
        
        console_logs = []
        page_errors = []
        
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={'width': 1280, 'height': 800})
            
            # Attach listeners
            page.on("console", lambda msg: console_logs.append(msg.text))
            page.on("pageerror", lambda exc: page_errors.append(str(exc)))
            
            try:
                page.goto(url, wait_until="networkidle")
                # Wait for any potential animations
                time.sleep(1)
                
                # Check for "Blank Screen" (simple body check)
                root_handle = page.locator("div#root")
                is_blank = False
                if root_handle.count() > 0:
                    bbox = root_handle.bounding_box()
                    if bbox and bbox['height'] == 0:
                        is_blank = True
                
                # NEW: Sentinel Placeholder Detection
                # Find elements with data-sentinel="placeholder"
                placeholders = page.locator("[data-sentinel='placeholder']")
                placeholder_count = placeholders.count()
                if placeholder_count > 0:
                    print(f"🛑 D1 Sentinel Alert: {placeholder_count} empty component placeholders detected!")
                    # Simulate a ReferenceError to trigger the Surgeon's repair loop
                    # We pick the first one's parent text or id as a hint
                    page_errors.append("ReferenceError: FunctionalJSX is not defined (Placeholder detected)")
                    is_blank = True

                page.screenshot(path=str(output_file), full_page=True)
                
            except Exception as e:
                page_errors.append(f"Navigation failed: {str(e)}")
                is_blank = True
            
            browser.close()
            
        return {
            "screenshot": output_file,
            "console_logs": console_logs,
            "page_errors": page_errors,
            "is_blank": is_blank
        }

    def stop_dev_server(self):
        """Cleanly shut down the dev server via Sentinel."""
        print(f"🛑 Stopping Sentinel monitor...")
        SentinelRegistry.stop_monitoring()
        self.port = None

def verify_epic_ui(project_path: str, route: str, epic_id: str) -> Dict:
    """Helper function for the Orchestrator to verify an epic visually."""
    demo = DemoAgent(project_path)
    screenshot_path = Path(project_path) / ".antigravity" / "screenshots" / f"{epic_id}_live.png"
    
    diagnostic = {}
    try:
        demo.start_dev_server()
        diagnostic = demo.capture_screenshot(route, str(screenshot_path))
    except Exception as e:
        diagnostic = {
            "error": str(e),
            "screenshot": None
        }
    finally:
        demo.stop_dev_server()
        
    return diagnostic
