class EmailRequests:
    def __init__(self, jobs):
        self._jobs = jobs

    def submit(self, request_id, recipient, template):
        if self._jobs.is_completed(request_id):
            return "already_completed"

        self._jobs.enqueue(
            {"id": request_id, "recipient": recipient, "template": template}
        )
        return "queued"
