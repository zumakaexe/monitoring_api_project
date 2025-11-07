# models.py

from dataclasses import dataclass
from datetime import datetime

@dataclass
class Metric:
    host: str
    cpu_usage: float
    mem_usage: float
    disk_usage: float
    timestamp: datetime
    source: str = "onprem"
