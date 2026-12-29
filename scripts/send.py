import os
import re

from common import cache
from producer.jobs import JobQueue
from producer.requests import EmailRequests

request_id = os.environ.get("ID", "")
if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", request_id):
    raise SystemExit("Use ID=order-123 (1-64 letters, digits, underscores or hyphens)")
requests = EmailRequests(JobQueue(cache()))
print(requests.submit(request_id, "demo@example.invalid", "Confirmation " + request_id))
