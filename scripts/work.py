import smtplib
import time
from email.message import EmailMessage
from email.utils import make_msgid

from redis.exceptions import OutOfMemoryError

from common import cache, database
from worker.consumer import Consumer
from worker.results import ResultStore


class SMTP:
    def send(self, recipient, template):
        msg = EmailMessage()
        msg["From"] = "lab@example.invalid"
        msg["To"] = recipient
        msg["Subject"] = template
        msg["Message-ID"] = make_msgid(domain="example.invalid")
        msg.set_content("Local laboratory notification: " + template)
        with smtplib.SMTP("maildev", 1025, timeout=5) as smtp:
            smtp.send_message(msg)
        return str(msg["Message-ID"])


r = cache()
with database() as db:
    worker = Consumer(r, SMTP(), ResultStore(db, r))
    while True:
        try:
            if not worker.process_next():
                time.sleep(0.2)
        except OutOfMemoryError as exc:
            print("claim_failed: OOM", exc)
            time.sleep(2)
