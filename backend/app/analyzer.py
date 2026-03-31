from __future__ import annotations

from io import BytesIO
import re
from typing import Any

import numpy as np
import pandas as pd

from .schemas import ColumnInfo, SuggestedChart


def _kind_for_series(series: pd.Series) -> str:
    if pd.api.types.is_numeric_dtype(series):
        return "numeric"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    return "categorical"


def parse_csv_to_df(content: bytes) -> pd.DataFrame:
    if not content:
        raise ValueError("Uploaded file is empty.")

    try:
        dataframe = pd.read_csv(BytesIO(content))
    except Exception as exc:
        raise ValueError("Could not parse CSV file. Please upload a valid CSV.") from exc

    if dataframe.empty:
        raise ValueError("CSV has no rows. Please upload a file with data.")

    dataframe.columns = [str(col).strip() for col in dataframe.columns]
    return dataframe


def detect_columns(df: pd.DataFrame) -> list[ColumnInfo]:
    details: list[ColumnInfo] = []
    for column in df.columns:
        series = df[column]
        details.append(
            ColumnInfo(
                name=column,
                dtype=str(series.dtype),
                kind=_kind_for_series(series),
                missing_values=int(series.isna().sum()),
            )
        )
    return details


def generate_insights(df: pd.DataFrame, columns: list[ColumnInfo]) -> list[str]:
    insights: list[str] = []

    for col in columns:
        if col.missing_values > 0:
            insights.append(f"Column '{col.name}' has {col.missing_values} missing values.")

    numeric_columns = [col.name for col in columns if col.kind == "numeric"]
    if len(numeric_columns) >= 2:
        corr_matrix = df[numeric_columns].corr(numeric_only=True)
        seen_pairs: set[tuple[str, str]] = set()

        for left in numeric_columns:
            for right in numeric_columns:
                if left == right:
                    continue
                pair = tuple(sorted((left, right)))
                if pair in seen_pairs:
                    continue

                seen_pairs.add(pair)
                value = corr_matrix.at[left, right]
                if pd.notna(value) and abs(value) >= 0.75:
                    relation = "positively" if value > 0 else "negatively"
                    insights.append(
                        f"Column '{left}' is highly {relation} correlated with '{right}' (r={value:.2f})."
                    )

    if not insights:
        insights.append("No strong anomalies detected. Dataset looks relatively clean.")

    return insights


def suggest_charts(df: pd.DataFrame, columns: list[ColumnInfo]) -> list[SuggestedChart]:
    suggestions: list[SuggestedChart] = []

    numeric_columns = [col.name for col in columns if col.kind == "numeric"]
    categorical_columns = [col.name for col in columns if col.kind == "categorical"]

    if categorical_columns and numeric_columns:
        suggestions.append(
            SuggestedChart(
                chart_type="bar",
                x=categorical_columns[0],
                y=numeric_columns[0],
                reason=(
                    f"Best chart for this dataset is a bar chart comparing {categorical_columns[0]} and {numeric_columns[0]}."
                ),
            )
        )

    if len(numeric_columns) >= 2:
        suggestions.append(
            SuggestedChart(
                chart_type="line",
                x=numeric_columns[0],
                y=numeric_columns[1],
                reason=f"A line chart can show trend relationship between {numeric_columns[0]} and {numeric_columns[1]}.",
            )
        )

    if categorical_columns:
        suggestions.append(
            SuggestedChart(
                chart_type="pie",
                x=categorical_columns[0],
                y=None,
                reason=f"A pie chart can show distribution across {categorical_columns[0]} categories.",
            )
        )

    return suggestions[:3]


def prepare_rows_for_chart(df: pd.DataFrame, limit: int = 1000) -> list[dict[str, Any]]:
    limited_df = df.head(limit).copy()

    for column in limited_df.columns:
        if pd.api.types.is_datetime64_any_dtype(limited_df[column]):
            limited_df[column] = limited_df[column].astype(str)

    sanitized_df = limited_df.replace({np.nan: None})
    return sanitized_df.to_dict(orient="records")


def parse_natural_language_query(
    query: str,
    available_columns: list[str],
) -> dict[str, str | None]:
    if not available_columns:
        raise ValueError("No columns available for chart mapping.")

    cleaned_query = query.lower().strip()
    by_match = re.split(r"\bby\b", cleaned_query, maxsplit=1)

    chart_type = "bar"
    if any(token in cleaned_query for token in ["trend", "over time", "line"]):
        chart_type = "line"
    elif any(token in cleaned_query for token in ["distribution", "share", "pie"]):
        chart_type = "pie"

    lower_columns = {col.lower(): col for col in available_columns}

    x_col: str | None = None
    y_col: str | None = None

    if len(by_match) == 2:
        left, right = by_match[0], by_match[1]
        for name, original in lower_columns.items():
            if name in right:
                x_col = original
                break
        for name, original in lower_columns.items():
            if name in left:
                y_col = original
                break

    if x_col is None:
        x_col = available_columns[0]
    if y_col is None and len(available_columns) > 1:
        y_col = available_columns[1]

    if chart_type == "pie":
        y_col = None

    return {
        "chart_type": chart_type,
        "x": x_col,
        "y": y_col,
    }
