from app.core.deepseek import DeepSeekClient
from app.workers.worker_base import WorkerBase


class ChatWorker(WorkerBase):
    name = "ChatWorker"

    def __init__(self, deepseek: DeepSeekClient) -> None:
        self.deepseek = deepseek

    async def run(self, text: str, plan: str | None = None) -> str:
        system_prompt = (
            "You are ChatWorker in HiveMind Portable. Answer clearly and helpfully. "
            "If the user asks for project changes, explain that TaskWorker should handle execution planning."
        )
        return await self.deepseek.complete(system_prompt, text)
