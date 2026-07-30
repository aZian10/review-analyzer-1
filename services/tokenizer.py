import tiktoken
from config.constants import TOKEN_ENCODING
from config.logging import logger

class Tokenizer:
    _encoding = None

    @classmethod
    def _get_encoding(cls):
        if cls._encoding is None:
            cls._encoding = tiktoken.get_encoding(TOKEN_ENCODING)
        return cls._encoding

    @classmethod
    def count_tokens(cls, text: str) -> int:
        """
        Counts the number of tokens in the text using the specified encoding.
        """
        if not text:
            return 0
        encoding = cls._get_encoding()
        return len(encoding.encode(text))