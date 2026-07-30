import json
import openai
from pathlib import Path
from config.settings import settings
from config.logging import logger
from models.analysis import AnalysisResult

class AIService:
    def __init__(self):
        self.client = openai.OpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL,
        )
        self.model = settings.MODEL_NAME
        self.provider = settings.AI_PROVIDER
        self.prompt_template = self._load_prompt_template()
        logger.info(f"AI service initialized — provider={self.provider}, model={self.model}")

    def _load_prompt_template(self) -> str:
        prompt_path = Path(__file__).parent.parent / "prompts" / "review_prompt.txt"
        with open(prompt_path, "r", encoding="utf-8") as f:
            return f.read()

    def analyze_review(self, review_text: str) -> AnalysisResult:
        """
        Sends the review to the AI and returns a structured AnalysisResult.
        """
        prompt = self.prompt_template.format(review_text=review_text)
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2
            )
            content = response.choices[0].message.content

            # Parse JSON
            data = json.loads(content)
            # Ensure all fields present
            return AnalysisResult(
                error_type=data.get("error_type", "Unknown"),
                component=data.get("component", "Unknown"),
                severity=data.get("severity", "Medium"),
                summary=data.get("summary", "No summary provided.")
            )
        except Exception as e:
            logger.error(f"AI analysis error: {e}")
            # Return a default result
            return AnalysisResult(
                error_type="Error",
                component="Unknown",
                severity="Low",
                summary=f"AI analysis failed: {str(e)}"
            )