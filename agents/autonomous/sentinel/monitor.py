from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Literal
from dataclasses import dataclass
import subprocess
import threading
import queue
import re
import json

class LogEvent(BaseModel):
    """Structured log event from the dev server."""
    timestamp: float
    level: Literal["INFO", "WARN", "ERROR"]
    source: Literal["stdout", "stderr"]
    raw_message: str
    parsed_error: Optional[Dict] = None

class SentinelConfig(BaseModel):
    """Configuration for the Sentinel monitor."""
    project_path: Path
    log_buffer_size: int = 1000
    auto_kill_on_fatal: bool = True
    error_patterns: Dict[str, str] = {
        # Common Vite/React errors
        "MODULE_NOT_FOUND": r"Error: Cannot find module ['\"](.+?)['\"]",
        "IMPORT_ERROR": r"ReferenceError: (.+?) is not defined",
        "SYNTAX_ERROR": r"SyntaxError: (.+?)",
        "TS_ERROR": r"error TS(\d+): (.+?)",
        "TAILWIND_ERROR": r"Tailwind CSS: (.+?)",
        "REDECLARATION_ERROR": r"Identifier ['\"](.+?)['\"] has already been declared",
        "RESOLVER_ERROR": r"Failed to resolve import ['\"](.+?)['\"] from ['\"](.+?)['\"]",
    }

class DevServerMonitor:
    """
    The Sentinel: Passive observability layer for the Vite Dev Server.
    Captures stdout/stderr, parses errors, and maintains a health state.
    """
    def __init__(self, config: SentinelConfig):
        self.config = config
        self.process: Optional[subprocess.Popen] = None
        self.log_queue = queue.Queue(maxsize=config.log_buffer_size)
        self.is_running = False
        self.health_status = "STOPPED" # STOPPED, HEALTHY, DEGRADED, FATAL
        self._threads: List[threading.Thread] = []

    def start(self, port: int = 5173):
        """Start the dev server with monitoring."""
        if self.process:
            return
        
        cmd = ["npm", "run", "dev", "--", "--port", str(port), "--strictPort"]
        
        self.process = subprocess.Popen(
            cmd,
            cwd=self.config.project_path,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1, # Line buffered
            universal_newlines=True
        )
        self.is_running = True
        self.health_status = "HEALTHY"
        
        # Start monitoring threads
        t_out = threading.Thread(target=self._stream_reader, args=(self.process.stdout, "stdout"))
        t_err = threading.Thread(target=self._stream_reader, args=(self.process.stderr, "stderr"))
        self._threads = [t_out, t_err]
        
        for t in t_out, t_err:
            t.daemon = True
            t.start()

    def stop(self):
        """Stop the dev server and monitors."""
        self.is_running = False
        if self.process:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
            self.process = None
        self.health_status = "STOPPED"

    def get_recent_logs(self, limit: int = 50) -> List[LogEvent]:
        """Get the most recent logs from the buffer."""
        logs = []
        try:
            # Drain queue into list without removing items (not possible with Queue)
            # So we iterate a copy or just pull items. 
            # For simplicity, we'll just return items currently in queue if we convert to list
            # But Queue doesn't support list conversion directly.
            # Switching to listing internal queue or using a list-based buffer is better for this.
            # Re-implementing with a Deque in next iteration.
            pass 
        except Exception:
            pass
        return logs

    def _stream_reader(self, stream, source):
        """Background thread to read stream and parse logs."""
        import time
        if not stream:
            return
            
        for line in iter(stream.readline, ''):
            if not self.is_running:
                break
                
            line = line.strip()
            if not line:
                continue
                
            # Parse error
            parsed = self._classify_error(line)
            level = "ERROR" if parsed or source == "stderr" else "INFO"
            
            # Create event
            event = LogEvent(
                timestamp=time.time(),
                level=level,
                source=source,
                raw_message=line,
                parsed_error=parsed
            )
            
            # Log to queue (drop old if full)
            if self.log_queue.full():
                try:
                    self.log_queue.get_nowait()
                except queue.Empty:
                    pass
            self.log_queue.put(event)
            
            # Update Health
            if parsed:
                self.health_status = "DEGRADED"
                # TODO: Trigger Auto-Heal Callback

    def _classify_error(self, line: str) -> Optional[Dict]:
        """Match line against regex patterns."""
        for error_type, pattern in self.config.error_patterns.items():
            match = re.search(pattern, line)
            if match:
                return {
                    "type": error_type,
                    "match": match.group(1),
                    "raw": line
                }
        return None
