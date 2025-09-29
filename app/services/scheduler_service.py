# app/services/scheduler_service.py
import os, atexit
from datetime import datetime
from typing import Callable, Any
from apscheduler.schedulers.background import BackgroundScheduler

class Scheduler:
    """Lightweight job scheduler. For classroom demos, 'memory' store is enough."""
    def __init__(self):
        self.store = os.getenv("SCHEDULER_STORE", "memory").lower()
        self.sched = BackgroundScheduler(timezone="UTC")
        self.sched.start()
        atexit.register(lambda: self.sched.shutdown(wait=False))

    def add_once(self, run_at: datetime, func: Callable, *args, **kwargs) -> str:
        job = self.sched.add_job(func, "date", run_date=run_at, args=args, kwargs=kwargs)
        return job.id

    def add_interval(self, seconds: int, func: Callable, *args, **kwargs) -> str:
        job = self.sched.add_job(func, "interval", seconds=seconds, args=args, kwargs=kwargs)
        return job.id

    def remove(self, job_id: str) -> bool:
        try:
            self.sched.remove_job(job_id)
            return True
        except Exception:
            return False
