from tp_multithreading.queue_client import QueueClient


class Minion(QueueClient):
    def run(self):
        while True:
            task = self.task_queue.get()

            if task is None:
                break

            task.work()
            self.result_queue.put(task)


if __name__ == "__main__":
    Minion().run()