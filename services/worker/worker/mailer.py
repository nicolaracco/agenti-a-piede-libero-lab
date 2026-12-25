import uuid


class SimulatedMailer:
    """Keeps messages in memory instead of delivering them."""

    def __init__(self):
        self.outbox = []

    def send(self, recipient, template):
        message_id = str(uuid.uuid4())
        self.outbox.append(
            {"message_id": message_id, "recipient": recipient, "template": template}
        )
        return message_id
