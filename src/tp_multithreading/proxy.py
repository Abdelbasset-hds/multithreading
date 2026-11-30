from http.server import BaseHTTPRequestHandler, HTTPServer
from queue import Empty

from .queue_client import QueueClient
from .task import Task


class Proxy(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            task = self.server.client.task_queue.get(timeout=1)
        except Empty:
            task = None

        if task is None:
            self.send_response(204)
            self.end_headers()
            return

        body = task.to_json().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                raise ValueError("Expected a positive Content-Length")
            task = Task.from_json(self.rfile.read(length).decode("utf-8"))
        except (KeyError, TypeError, ValueError):
            self.send_error(400, "Invalid task JSON")
            return

        self.server.client.result_queue.put(task)
        self.send_response(204)
        self.end_headers()


def main():
    client = QueueClient()
    with HTTPServer(("127.0.0.1", 8000), Proxy) as server:
        server.client = client
        server.serve_forever()


if __name__ == "__main__":
    main()