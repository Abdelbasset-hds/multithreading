from multiprocessing.managers import BaseManager
from queue import Queue


class QueueManager(BaseManager):
    pass


if __name__ == "__main__":
    task_queue = Queue()
    result_queue = Queue()

    QueueManager.register("task_queue", callable=lambda: task_queue)
    QueueManager.register("result_queue", callable=lambda: result_queue)

    manager = QueueManager(address=("127.0.0.1", 5000), authkey=b"tp2")
    manager.get_server().serve_forever()