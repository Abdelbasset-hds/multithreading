import numpy as np

from tp_multithreading.queue_client import QueueClient
from tp_multithreading.task import Task


class Boss(QueueClient):
    def __init__(self):
        super().__init__()
        self.id = 0

    def create_task(self):
        task = Task(identifier=self.id)
        self.id += 1
        return task

    def run(self, task_count=10, minion_count=2):
        pending = set()
        for _ in range(task_count):
            task = self.create_task()
            pending.add(task.identifier)
            self.task_queue.put(task)

        for _ in range(minion_count):
            self.task_queue.put(None)

        for _ in range(task_count):
            task = self.result_queue.get()
            if task.identifier not in pending:
                raise SystemExit(f"Résultat inattendu pour la tâche {task.identifier}")
            if not np.allclose(task.a @ task.x, task.b):
                raise SystemExit(f"Résultat incorrect pour la tâche {task.identifier}")
            pending.remove(task.identifier)
            print(f"Tâche {task.identifier} vérifiée en {task.time:.3f} s")


def main():
    Boss().run()


if __name__ == "__main__":
    main()
