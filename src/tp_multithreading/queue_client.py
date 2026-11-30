from tp_multithreading.queue_manager import QueueManager


QueueManager.register("task_queue")
QueueManager.register("result_queue")


class QueueClient:
    def __init__(self):
        self.manager = QueueManager(
            address=("127.0.0.1", 5000),
            authkey=b"tp2",
        )
        self.manager.connect()
        self.task_queue = self.manager.task_queue()
        self.result_queue = self.manager.result_queue()