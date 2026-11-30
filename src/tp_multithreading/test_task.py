import unittest

import numpy as np

from tp_multithreading.task import Task


class TestTask(unittest.TestCase):
    def test_solution(self):
        task = Task(size=100)

        task.work()

        np.testing.assert_allclose(
            task.a @ task.x,
            task.b,
        )

    def test_json_round_trip(self):
        a = Task(identifier=1, size=3)
        a.work()

        txt = a.to_json()
        b = Task.from_json(txt)

        self.assertIsNot(a, b)
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()