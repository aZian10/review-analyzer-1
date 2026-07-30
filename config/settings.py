import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "openai")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "")
    MODEL_NAME: str = os.getenv("MODEL_NAME", "")
    COST_PER_1M_TOKENS: float = float(os.getenv("COST_PER_1M_TOKENS", "2.5"))

    def __init__(self):
        if self.AI_PROVIDER == "ollama":
            self.OPENAI_BASE_URL = self.OPENAI_BASE_URL or "http://localhost:11434/v1"
            self.MODEL_NAME = self.MODEL_NAME or "qwen3:8b"
            self.OPENAI_API_KEY = self.OPENAI_API_KEY or "ollama"
        else:
            self.OPENAI_BASE_URL = self.OPENAI_BASE_URL or "https://api.openai.com/v1"
            self.MODEL_NAME = self.MODEL_NAME or "gpt-3.5-turbo"

settings = Settings()