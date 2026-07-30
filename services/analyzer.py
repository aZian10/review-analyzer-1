from typing import List, Dict, Optional
from pathlib import Path
from models.review import Review
from models.analysis import AnalysisResult
from services.translator import Translator
from services.tokenizer import Tokenizer
from services.ai_service import AIService
from config.logging import logger

class ReviewAnalyzer:
    def __init__(self):
        self.ai_service = AIService()

    def process_reviews(
        self,
        reviews_dict: Dict[str, List[str]],
        translate: bool = True
    ) -> List[Dict]:
        """
        Processes all reviews from the dictionary.
        Returns a list of dictionaries suitable for export.
        """
        all_results = []
        for source_file, reviews in reviews_dict.items():
            for review_text in reviews:
                result = self._process_single_review(source_file, review_text, translate)
                all_results.append(result)
        return all_results

    def _process_single_review(
        self,
        source_file: str,
        original_text: str,
        translate: bool
    ) -> Dict:
        # Count original tokens
        original_tokens = Tokenizer.count_tokens(original_text)

        # Translate if needed
        translated_text = None
        translated_tokens = 0
        if translate:
            translated_text = Translator.translate(original_text, target="en")
            if translated_text is None:
                # Fallback to original
                translated_text = original_text
            translated_tokens = Tokenizer.count_tokens(translated_text)
        else:
            translated_text = original_text
            translated_tokens = original_tokens

        # Token savings
        token_savings = max(0, original_tokens - translated_tokens)

        # AI analysis (use translated text if available, else original)
        text_for_ai = translated_text if translate else original_text
        analysis = self.ai_service.analyze_review(text_for_ai)

        # Build export row
        row = {
            "source_file": source_file,
            "original_review": original_text,
            "english_review": translated_text,
            "original_tokens": original_tokens,
            "english_tokens": translated_tokens,
            "token_savings": token_savings,
            "error_type": analysis.error_type,
            "component": analysis.component,
            "severity": analysis.severity,
            "summary": analysis.summary,
        }
        return row