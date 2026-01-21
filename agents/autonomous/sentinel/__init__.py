from pathlib import Path
from typing import Deque, List, Optional
from collections import deque
from .monitor import DevServerMonitor, SentinelConfig, LogEvent

class SentinelRegistry:
    """
    Singleton-like registry to manage active monitors for the Orchestrator.
    Currently supports one active project at a time.
    """
    _current_monitor: Optional[DevServerMonitor] = None

    @classmethod
    def start_monitoring(cls, project_path: Path, port: int = 5173) -> DevServerMonitor:
        """Initialize and start a monitor for the given project."""
        import time
        import os

        if cls._current_monitor:
            cls._current_monitor.stop()
            time.sleep(1)  # Wait for graceful shutdown

        # Force-kill any lingering processes on this port
        # This prevents HMR instability from orphaned dev servers
        os.system(f"lsof -ti:{port} | xargs kill -9 2>/dev/null || true")

        config = SentinelConfig(project_path=project_path)
        monitor = DevServerMonitor(config)
        monitor.start(port)
        cls._current_monitor = monitor
        return monitor

    @classmethod
    def stop_monitoring(cls):
        """Stop the active monitor."""
        if cls._current_monitor:
            cls._current_monitor.stop()
            cls._current_monitor = None

    @classmethod
    def get_latest_errors(cls, limit: int = 100) -> List[LogEvent]:
        """Retrieve structured errors from the active monitor."""
        if not cls._current_monitor:
            return []

        # Extract all events from the queue
        events = []
        while not cls._current_monitor.log_queue.empty() and len(events) < limit:
            try:
                event = cls._current_monitor.log_queue.get_nowait()
                if event.level == "ERROR" or event.parsed_error:
                    events.append(event)
            except:
                break

        return events
