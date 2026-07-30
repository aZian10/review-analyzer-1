# AI Review Analyzer

This application processes Excel files containing customer reviews, translates them (optional), analyzes them with an AI model to extract technical issues, and generates a detailed report with cost savings.

## Features
- Supports single Excel file or entire folder of Excel files.
- Automatically detects review column.
- Optional translation from Spanish to English to reduce token usage.
- Token counting and cost estimation.
- AI analysis for error type, component, severity, and summary.
- Exports Excel report with details and cost summary.

## Installation
1. Clone the repository.
2. Create a virtual environment (optional).
3. Install dependencies:
   ```bash
   pip install -r requirements.txt