from .queue_client import QueueClient
from .task import Task


class Boss(QueueClient):
    def __init__(self):
        super().__init__()
        self.id = 0
    def create_task(self):
        task = Task(identifier = self.id)
        self.id += 1
        return task