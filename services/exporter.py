import pandas as pd
from pathlib import Path
from typing import List, Dict
from datetime import datetime
from config.logging import logger

class Exporter:
    @staticmethod
    def export_to_excel(rows: List[Dict], cost_report: Dict, output_dir: Path = Path("outputs")) -> Path:
        """
        Exports the rows and cost report to an Excel file.
        Returns the path to the generated file.
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"review_analysis_{timestamp}.xlsx"
        filepath = output_dir / filename

        # Convert rows to DataFrame
        df = pd.DataFrame(rows)

        # Add a summary sheet
        summary_data = {
            "Metric": [
                "Total Original Tokens",
                "Total Translated Tokens",
                "Saved Tokens",
                "Estimated Cost Without Translation ($)",
                "Estimated Cost With Translation ($)",
                "Total Savings ($)"
            ],
            "Value": [
                cost_report["total_original_tokens"],
                cost_report["total_translated_tokens"],
                cost_report["saved_tokens"],
                round(cost_report["estimated_cost_without_translation"], 4),
                round(cost_report["estimated_cost_with_translation"], 4),
                round(cost_report["total_savings"], 4)
            ]
        }
        summary_df = pd.DataFrame(summary_data)

        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Reviews', index=False)
            summary_df.to_excel(writer, sheet_name='Cost Report', index=False)

        logger.info(f"Exported report to {filepath}")
        return filepath