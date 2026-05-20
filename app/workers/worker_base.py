from abc import ABC, abstractmethod


class WorkerBase(ABC):
    name = "worker"

    @abstractmethod
    async def run(self, text: str, plan: str | None = None) -> str:
        raise NotImplementedError
