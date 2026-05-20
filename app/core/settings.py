import json
from dataclasses import dataclass

from app.core.paths import SETTINGS_PATH, ensure_portable_dirs


@dataclass(frozen=True)
class AppSettings:
    deepseek_api_key: str = ""
    deepseek_model: str = "deepseek-chat"

    @property
    def has_api_key(self) -> bool:
        return bool(self.deepseek_api_key.strip())


class SettingsStore:
    def __init__(self) -> None:
        ensure_portable_dirs()

    def load(self) -> AppSettings:
        if not SETTINGS_PATH.exists():
            return AppSettings()

        with SETTINGS_PATH.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return AppSettings(
            deepseek_api_key=str(data.get("deepseek_api_key", "")).strip(),
            deepseek_model=str(data.get("deepseek_model", "deepseek-chat")).strip() or "deepseek-chat",
        )

    def save(self, settings: AppSettings) -> AppSettings:
        ensure_portable_dirs()
        payload = {
            "deepseek_api_key": settings.deepseek_api_key.strip(),
            "deepseek_model": settings.deepseek_model.strip() or "deepseek-chat",
        }
        with SETTINGS_PATH.open("w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2)
        return self.load()
