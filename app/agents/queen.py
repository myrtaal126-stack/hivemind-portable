from app.core.deepseek import DeepSeekClient


class QueenAgent:
    def __init__(self, deepseek: DeepSeekClient) -> None:
        self.deepseek = deepseek

    async def plan(self, task: str) -> str:
        system_prompt = (
            "You are QueenAgent, the planning center of a portable HiveMind AI. "
            "Create a practical, concise plan. Prefer numbered steps. "
            "Do not claim file changes were made unless a worker actually made them."
        )
        user_prompt = f"Plan this task for the hive:\n\n{task}"
        return await self.deepseek.complete(system_prompt, user_prompt)
