from typing import Any

from pydantic import BaseModel


class ColumnInfo(BaseModel):
    name: str
    dtype: str
    kind: str
    missing_values: int


class SuggestedChart(BaseModel):
    chart_type: str
    x: str
    y: str | None = None
    reason: str


class AnalyzeResponse(BaseModel):
    columns: list[ColumnInfo]
    insights: list[str]
    suggested_charts: list[SuggestedChart]
    rows: list[dict[str, Any]]


class NaturalLanguageChartRequest(BaseModel):
    query: str
    available_columns: list[str]


class NaturalLanguageChartResponse(BaseModel):
    chart_type: str
    x: str
    y: str | None = None
    title: str
    reason: str


class QueryResponse(BaseModel):
    x: str
    y: str | None = None
    chart: str


class AIChartSuggestion(BaseModel):
    chart_type: str
    x: str
    y: str | None = None
    reason: str


class AICombinedResponse(BaseModel):
    insights: list[str]
    suggested_charts: list[AIChartSuggestion]
    query_mapping: QueryResponse
