from pydantic import BaseModel


class CostReport(BaseModel):
    total_original_tokens: int
    total_translated_tokens: int
    saved_tokens: int
    estimated_cost_without_translation: float
    estimated_cost_with_translation: float
    total_savings: float