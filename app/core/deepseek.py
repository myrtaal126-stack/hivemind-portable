from openai import AsyncOpenAI

from app.core.settings import AppSettings


class MissingAPIKeyError(RuntimeError):
    pass


class DeepSeekClient:
    def __init__(self, settings: AppSettings) -> None:
        self.settings = settings

    async def complete(self, system_prompt: str, user_prompt: str) -> str:
        if not self.settings.has_api_key:
            raise MissingAPIKeyError("DeepSeek API key is not configured.")

        client = AsyncOpenAI(
            api_key=self.settings.deepseek_api_key,
            base_url="https://api.deepseek.com",
        )
        response = await client.chat.completions.create(
            model=self.settings.deepseek_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.choices[0].message.content or ""
