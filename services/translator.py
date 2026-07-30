from deep_translator import GoogleTranslator
from typing import Optional
from config.logging import logger

class Translator:
    @staticmethod
    def translate(text: str, target: str = "en") -> Optional[str]:
        """
        Translates text to the target language using Google Translate.
        Returns None if translation fails.
        """
        try:
            translator = GoogleTranslator(source='auto', target=target)
            translated = translator.translate(text)
            logger.debug(f"Translated: {translated[:50]}...")
            return translated
        except Exception as e:
            logger.error(f"Translation error: {e}")
            return None