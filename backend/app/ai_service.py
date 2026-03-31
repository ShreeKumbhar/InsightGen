from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

from .schemas import AICombinedResponse

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

MODEL_NAME = "gpt-4.1-mini"

COMBINED_SYSTEM_PROMPT = """
You are a data analyst assistant for InsightGen.
You must always return STRICT JSON only, with no markdown and no extra text.

Output schema (always include all keys):
{
  "insights": ["..."],
  "suggested_charts": [
    {
      "chart_type": "bar|line|pie",
      "x": "column_name",
      "y": "column_name_or_null",
      "reason": "simple reason"
    }
  ],
  "query_mapping": {
    "x": "column_name_or_empty",
    "y": "column_name_or_null",
    "chart": "bar|line|pie"
  }
}

Rules:
- Use simple, beginner-friendly English.
- For task='analyze': generate 5-7 insights and up to 3 chart suggestions.
- For task='query': focus on accurate query_mapping.
- Use only columns from available_columns.
- If no suitable y-axis exists, set y to null.
- If a value cannot be determined, use empty string for text fields.
- Keep output valid JSON.
""".strip()


def build_dataset_summary(df: pd.DataFrame, max_categories: int = 5) -> dict[str, Any]:
    numeric = df.select_dtypes(include=["number"])  # noqa: PD901
    categorical = df.select_dtypes(exclude=["number"])  # noqa: PD901

    numeric_stats: dict[str, Any] = {}
    for col in numeric.columns:
        series = numeric[col].dropna()
        numeric_stats[col] = {
            "mean": float(series.mean()) if not series.empty else None,
            "min": float(series.min()) if not series.empty else None,
            "max": float(series.max()) if not series.empty else None,
        }

    categorical_top_values: dict[str, list[str]] = {}
    for col in categorical.columns:
        top = (
            categorical[col]
            .dropna()
            .astype(str)
            .value_counts()
            .head(max_categories)
            .index.tolist()
        )
        categorical_top_values[col] = top

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": [str(c) for c in df.columns],
        "missing_values": {str(c): int(df[c].isna().sum()) for c in df.columns},
        "numeric_stats": numeric_stats,
        "categorical_top_values": categorical_top_values,
        "sample_rows": df.head(5).replace({pd.NA: None}).to_dict(orient="records"),
    }


def generate_ai_response(
    *,
    task: str,
    dataset_summary: dict[str, Any],
    available_columns: list[str],
    user_query: str | None = None,
) -> AICombinedResponse | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    client = OpenAI(api_key=api_key)

    user_payload = {
        "task": task,
        "available_columns": available_columns,
        "dataset_summary": dataset_summary,
        "user_query": user_query or "",
    }

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            temperature=0.2,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": COMBINED_SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(user_payload)},
            ],
        )

        content = response.choices[0].message.content or "{}"
        parsed = json.loads(content)
        return AICombinedResponse.model_validate(parsed)
    except Exception:
        return None
