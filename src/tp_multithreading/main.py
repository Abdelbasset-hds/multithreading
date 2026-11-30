from .boss import Boss

def main():
    boss = Boss()
    nombre_taches = 5
    nombre_minions = 2

    for _ in range(nombre_taches):
        boss.task_queue.put(boss.create_task())

    for _ in range(nombre_minions):
        boss.task_queue.put(None)

    for _ in range(nombre_taches):
        task = boss.result_queue.get()
        print(f"Tâche {task.identifier} terminée en {task.time:.3f} s")


if __name__ == "__main__":
    main()