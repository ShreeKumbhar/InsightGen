from io import BytesIO

import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse, StreamingResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from .ai_service import build_dataset_summary, generate_ai_response
from .analyzer import (
    detect_columns,
    generate_insights,
    parse_csv_to_df,
    parse_natural_language_query,
    prepare_rows_for_chart,
    suggest_charts,
)
from .schemas import (
    AnalyzeResponse,
    NaturalLanguageChartRequest,
    NaturalLanguageChartResponse,
    QueryResponse,
    SuggestedChart,
)

app = FastAPI(title="InsightGen API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1):\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze(file: UploadFile = File(...)) -> AnalyzeResponse:
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")

    content = await file.read()

    try:
        dataframe = parse_csv_to_df(content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    columns = detect_columns(dataframe)
    insights = generate_insights(dataframe, columns)
    suggested = suggest_charts(dataframe, columns)
    rows = prepare_rows_for_chart(dataframe)

    dataset_summary = build_dataset_summary(dataframe)
    ai_output = generate_ai_response(
        task="analyze",
        dataset_summary=dataset_summary,
        available_columns=[col.name for col in columns],
    )

    if ai_output and ai_output.insights:
        insights = ai_output.insights
    if ai_output and ai_output.suggested_charts:
        suggested = [
            SuggestedChart(
                chart_type=item.chart_type,
                x=item.x,
                y=item.y,
                reason=item.reason,
            )
            for item in ai_output.suggested_charts
        ]

    return AnalyzeResponse(
        columns=columns,
        insights=insights,
        suggested_charts=suggested,
        rows=rows,
    )


@app.post("/query", response_model=QueryResponse)
def query(payload: NaturalLanguageChartRequest) -> QueryResponse:
    if not payload.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    # For query understanding, only lightweight summary is needed.
    dataset_summary = {
        "columns": payload.available_columns,
        "note": "No row data is sent from this endpoint.",
    }
    ai_output = generate_ai_response(
        task="query",
        dataset_summary=dataset_summary,
        available_columns=payload.available_columns,
        user_query=payload.query,
    )

    if not ai_output or not ai_output.query_mapping.x:
        try:
            fallback = parse_natural_language_query(payload.query, payload.available_columns)
            return QueryResponse(
                x=str(fallback["x"]),
                y=fallback["y"],
                chart=str(fallback["chart_type"]),
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    mapping = ai_output.query_mapping

    return QueryResponse(x=mapping.x, y=mapping.y, chart=mapping.chart)


@app.post("/query-chart", response_model=NaturalLanguageChartResponse)
def query_chart(payload: NaturalLanguageChartRequest) -> NaturalLanguageChartResponse:
    if not payload.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    try:
        mapping = parse_natural_language_query(payload.query, payload.available_columns)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return NaturalLanguageChartResponse(
        chart_type=str(mapping["chart_type"]),
        x=str(mapping["x"]),
        y=mapping["y"],
        title=f"{payload.query.strip().capitalize()}",
        reason="Chart is mapped from your natural language request.",
    )


@app.post("/export-insights/txt", response_class=PlainTextResponse)
def export_insights_txt(insights: list[str]) -> str:
    return "\n".join(f"- {item}" for item in insights)


@app.post("/export-insights/pdf")
def export_insights_pdf(insights: list[str]) -> StreamingResponse:
    pdf_stream = BytesIO()
    pdf_canvas = canvas.Canvas(pdf_stream, pagesize=A4)

    width, height = A4
    y = height - 50

    pdf_canvas.setFont("Helvetica-Bold", 16)
    pdf_canvas.drawString(50, y, "InsightGen Analysis Report")
    y -= 30

    pdf_canvas.setFont("Helvetica", 11)
    for line in insights:
        if y < 50:
            pdf_canvas.showPage()
            pdf_canvas.setFont("Helvetica", 11)
            y = height - 50
        pdf_canvas.drawString(50, y, f"- {line}")
        y -= 20

    pdf_canvas.save()
    pdf_stream.seek(0)

    return StreamingResponse(
        pdf_stream,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=insights-report.pdf"},
    )
