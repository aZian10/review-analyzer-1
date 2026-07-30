# Excel Structure — Customer Reviews Dataset

## Columns

| Column | Description | Data Type | Example | Possible Use | Potential Issues |
|--------|-------------|-----------|---------|--------------|------------------|
| `id_cliente` | Unique identifier for each customer | Integer or String | `10234` | Primary key, joining with other tables, deduplication | Missing values would break referential integrity; ensure no duplicates |
| `cliente` | Full name of the customer | String | `"María García López"` | Personalization, customer segmentation, CRM integration | Name variations (nicknames, typos), missing values |
| `ciudad` | City where the customer is located | String | `"Bogotá"` | Geographic analysis, regional trend detection, logistics | Inconsistent spelling, missing values, city/country confusion |
| `producto` | Product name or identifier | String | `"Smartphone X200"` | Product-level sentiment, issue clustering, inventory insights | Variant naming inconsistencies, abbreviations, special characters |
| `reseña` | Free-text customer review / opinion | String | `"El teléfono se apaga sin razón cada dos días."` | NLP, sentiment analysis, topic extraction, AI-powered issue detection | Encoding issues (accents emojis), HTML entities, missing/null values, spam reviews |

## Summary

The dataset represents customer reviews for various products, linking feedback to specific customers and their geographic location. Each row captures a single review left by a customer after purchasing a product.

- **Primary key**: `id_cliente` (assuming one review per customer per product; otherwise a composite key `(id_cliente, producto)` may be needed)
- **Categorical columns**: `cliente`, `ciudad`, `producto`
- **Free-text column**: `reseña` (target for NLP / AI analysis)
- **Numeric/ID column**: `id_cliente`

## Preprocessing Recommendations

1. **Missing values**: Drop or impute rows with null `reseña`; impute or flag missing `ciudad`.
2. **Text normalization**: Lowercase, remove extra whitespace, handle accents and special characters in `reseña`.
3. **Encoding**: Ensure UTF-8; convert common HTML entities (`&amp;`, `&ntilde;`, etc.).
4. **Deduplication**: Check `(id_cliente, producto)` pairs for duplicate reviews.
5. **Language detection**: Detect and standardize language in `reseña` before translation or analysis.
6. **Categorical encoding**: Encode `ciudad` and `producto` for ML models (one-hot, label, or embedding).
7. **Sentiment / issue extraction**: Use `reseña` as input for AI analysis (error type, severity, component, summary).
