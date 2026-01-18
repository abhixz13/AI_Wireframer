import json
import time
from pathlib import Path
from typing import List, Dict, Any

class TelemetryWriter:
    def __init__(self, ui_public_dir: Path):
        self.output_file = ui_public_dir / "telemetry.json"
        self.data = {
            "srr": 1.0, # Self Recovery Rate (starts optimistic)
            "total_builds": 0,
            "total_crashes": 0,
            "successful_heals": 0,
            "events": []
        }
        self._ensure_dir()

    def _ensure_dir(self):
        if not self.output_file.parent.exists():
            self.output_file.parent.mkdir(parents=True, exist_ok=True)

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
            with open(self.output_file, "w") as f:
                json.dump(self.data, f, indent=2)
        except Exception as e:
            print(f"⚠️ Telemetry write failed: {e}")
