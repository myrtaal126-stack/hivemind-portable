from app.workers.chat_worker import ChatWorker
from app.workers.task_worker import TaskWorker
from app.workers.worker_base import WorkerBase


class Router:
    def __init__(self, chat_worker: ChatWorker, task_worker: TaskWorker) -> None:
        self.chat_worker = chat_worker
        self.task_worker = task_worker

    def select(self, mode: str, text: str) -> WorkerBase:
        if mode == "task":
            return self.task_worker

        task_words = ("plan", "task", "steps", "break down", "拆解", "计划", "任务")
        if any(word in text.lower() for word in task_words):
            return self.task_worker

        return self.chat_worker
