# app/services/jitsi_service.py
import os, secrets

class JitsiLink:
    def __init__(self):
        self.base = os.getenv("JITSI_BASE_URL", "https://meet.jit.si")

    def new_room(self, prefix: str = "slc") -> str:
        token = secrets.token_urlsafe(8)
        return f"{self.base}/{prefix}-{token}"
