from typing import List, Dict
from config.settings import settings

class CostCalculator:
    @staticmethod
    def calculate_costs(all_rows: List[Dict]) -> Dict:
        """
        Calculates cost metrics based on the rows.
        Returns a dict with total_original_tokens, total_translated_tokens,
        saved_tokens, estimated_cost_without_translation, estimated_cost_with_translation, total_savings.
        """
        total_original = sum(row["original_tokens"] for row in all_rows)
        total_translated = sum(row["english_tokens"] for row in all_rows)
        saved = total_original - total_translated

        cost_per_million = settings.COST_PER_1M_TOKENS
        cost_without = (total_original / 1_000_000) * cost_per_million
        cost_with = (total_translated / 1_000_000) * cost_per_million
        savings = cost_without - cost_with

        return {
            "total_original_tokens": total_original,
            "total_translated_tokens": total_translated,
            "saved_tokens": saved,
            "estimated_cost_without_translation": cost_without,
            "estimated_cost_with_translation": cost_with,
            "total_savings": savings,
        }