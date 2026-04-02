"""
logger.py
-----------
Structured logging with per-agent timing and execution traces.

Features:
- JSON-structured log entries for observability
- Execution timer context manager for agent/task timing
- Execution trace collector for API response enrichment
"""

import logging
import time
from contextlib import contextmanager
from typing import Optional
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger("agentic")


def log_info(message: str):
    logger.info(message)


def log_warning(message: str):
    logger.warning(message)


def log_error(message: str):
    logger.error(message)


# ============================================
# EXECUTION TIMER
# ============================================

@contextmanager
def execution_timer(label: str):
    """
    Context manager that times a block of code.
    
    Usage:
        with execution_timer("researcher") as timer:
            result = agent.run(input)
        print(timer.duration_ms)  # 1234.56
    """
    timer = Timer(label)
    timer.start()
    try:
        yield timer
    finally:
        timer.stop()
        log_info(f"⏱️  [{label}] completed in {timer.duration_ms:.0f}ms")


class Timer:
    """Simple timer for tracking execution duration."""

    def __init__(self, label: str):
        self.label = label
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        self.duration_ms: float = 0

    def start(self):
        self.start_time = time.time()

    def stop(self):
        self.end_time = time.time()
        if self.start_time:
            self.duration_ms = (self.end_time - self.start_time) * 1000


# ============================================
# EXECUTION TRACE
# ============================================

class ExecutionTrace:
    """
    Collects execution trace data for a single agentic run.
    Attached to API responses for observability.
    """

    def __init__(self):
        self.start_time = datetime.now().isoformat()
        self.entries: list[dict] = []
        self._run_start = time.time()

    def add_entry(self, node: str, status: str, duration_ms: float = 0,
                  details: str = ""):
        self.entries.append({
            "node": node,
            "status": status,
            "duration_ms": round(duration_ms, 1),
            "details": details[:200] if details else "",
            "timestamp": datetime.now().isoformat(),
        })

    def get_summary(self) -> dict:
        total_ms = (time.time() - self._run_start) * 1000
        return {
            "start_time": self.start_time,
            "total_duration_ms": round(total_ms, 1),
            "node_count": len(self.entries),
            "entries": self.entries,
        }


# Global trace for current execution (reset per request)
_current_trace: Optional[ExecutionTrace] = None


def start_trace() -> ExecutionTrace:
    global _current_trace
    _current_trace = ExecutionTrace()
    return _current_trace


def get_trace() -> Optional[ExecutionTrace]:
    return _current_trace


def add_trace_entry(node: str, status: str, duration_ms: float = 0, details: str = ""):
    if _current_trace:
        _current_trace.add_entry(node, status, duration_ms, details)
