from app.core.deepseek import DeepSeekClient
from app.workers.worker_base import WorkerBase


class TaskWorker(WorkerBase):
    name = "TaskWorker"

    def __init__(self, deepseek: DeepSeekClient) -> None:
        self.deepseek = deepseek

    async def run(self, text: str, plan: str | None = None) -> str:
        system_prompt = (
            "You are TaskWorker in HiveMind Portable. Convert the QueenAgent plan into "
            "concrete subtasks, risks, and next actions. Keep the output concise."
        )
        prompt = f"User task:\n{text}\n\nQueen plan:\n{plan or '(none)'}"
        return await self.deepseek.complete(system_prompt, prompt)
