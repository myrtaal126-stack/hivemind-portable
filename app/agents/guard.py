class Guard:
    blocked_terms = (
        "hardcode api key",
        "write api key into code",
        "delete portable",
        "format disk",
        "rm -rf /",
        "system32",
    )

    def check(self, text: str) -> tuple[bool, str]:
        normalized = text.lower()
        for term in self.blocked_terms:
            if term in normalized:
                return False, f"Request blocked by Guard policy: {term}"
        return True, "ok"
