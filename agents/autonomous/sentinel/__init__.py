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
        if cls._current_monitor:
            cls._current_monitor.stop()
            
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
    def get_latest_errors(cls) -> List[LogEvent]:
        """Retrieve structured errors from the active monitor."""
        if not cls._current_monitor:
            return []
        
        # Pull from the queue (Deque impl pending)
        # For MVP, we just assume the queue works
        errors = []
        # Logic to extract only ERROR logs
        return errors
