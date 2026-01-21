import json
import time
import threading
from pathlib import Path
from typing import List, Dict, Any, Optional

class TelemetryWriter:
    def __init__(self, ui_public_dir: Path):
        self.output_file = ui_public_dir / "telemetry.json"
        self.data = {
            "srr": 1.0, # Self Recovery Rate (starts optimistic)
            "total_builds": 0,
            "total_crashes": 0,
            "successful_heals": 0,
            "active_agent": "IDLE",
            "active_tool": "NONE",
            "total_tool_calls": 0,
            "last_updated": time.time(),
            "events": []
        }
        self._ensure_dir()
        
        # Phase E: Heartbeat Pulse
        self._stop_heartbeat = threading.Event()
        self._heartbeat_thread = threading.Thread(target=self._heartbeat_loop, daemon=True)
        self._heartbeat_thread.start()

    def _ensure_dir(self):
        if not self.output_file.parent.exists():
            self.output_file.parent.mkdir(parents=True, exist_ok=True)

    def _heartbeat_loop(self):
        """Continuously updates last_updated while the process is alive."""
        while not self._stop_heartbeat.is_set():
            self._flush()
            time.sleep(2)

    def stop(self):
        """Reset active state and stop the heartbeat."""
        self._stop_heartbeat.set()
        self.data["active_agent"] = "IDLE"
        self.data["active_tool"] = "NONE"
        self._flush()
        # Briefly wait for thread to notice the stop
        if self._heartbeat_thread.is_alive():
            self._heartbeat_thread.join(timeout=0.5)

    def log_event(self, event_type: str, message: str):
        """Log a significant event (CRASH, HEAL, BUILD)."""
        event = {
            "timestamp": time.time(),
            "type": event_type,
            "message": message
        }
        self.data["events"].insert(0, event) # Newest first
        self.data["events"] = self.data["events"][:50] # Keep last 50
        self._flush()

    def set_active_agent(self, agent_name: str):
        """Update the currently active agent."""
        self.data["active_agent"] = agent_name
        self.log_event("AGENT_START", f"Switched to {agent_name}")
        self._flush()

    def set_active_tool(self, tool_name: str, params: str = ""):
        """Update the currently active tool and increment call count."""
        self.data["active_tool"] = tool_name
        self.data["total_tool_calls"] += 1
        message = f"Calling tool: {tool_name}"
        if params:
            message += f" with params: {params[:100]}..."
        self.log_event("TOOL_CALL", message)
        self._flush()

    def clear_active_tool(self):
        """Reset the active tool indicator."""
        self.data["active_tool"] = "NONE"
        self._flush()

    def record_build(self, crashed: bool):
        self.data["total_builds"] += 1
        if crashed:
            self.data["total_crashes"] += 1
        self._recalc_metrics()
        self._flush()

    def record_heal(self, success: bool):
        if success:
            self.data["successful_heals"] += 1
        self._recalc_metrics()
        self._flush()

    def _recalc_metrics(self):
        # SRR = Heals / Crashes
        if self.data["total_crashes"] == 0:
            self.data["srr"] = 1.0
        else:
            self.data["srr"] = self.data["successful_heals"] / self.data["total_crashes"]

    def _flush(self):
        try:
            self.data["last_updated"] = time.time()
            with open(self.output_file, "w") as f:
                json.dump(self.data, f, indent=2)
        except Exception as e:
            # Silence thread errors during shutdown
            if not self._stop_heartbeat.is_set():
                print(f"⚠️ Telemetry write failed: {e}")
