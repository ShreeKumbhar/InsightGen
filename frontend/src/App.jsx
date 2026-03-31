import { useMemo, useState } from 'react';
import ChartBuilder from './components/ChartBuilder';
import ColumnsList from './components/ColumnsList';
import FileUpload from './components/FileUpload';
import InsightsPanel from './components/InsightsPanel';
import NaturalLanguageQuery from './components/NaturalLanguageQuery';
import SectionCard from './components/SectionCard';
import Spinner from './components/Spinner';
import {
  analyzeCsv,
  exportInsightsPdf,
  exportInsightsTxt,
  queryChartNaturalLanguage,
} from './services/api';

function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

export default function App() {
  const [analysis, setAnalysis] = useState({
    columns: [],
    insights: [],
    suggested_charts: [],
    rows: [],
  });
  const [selectedX, setSelectedX] = useState('');
  const [selectedY, setSelectedY] = useState('');
  const [chartType, setChartType] = useState('bar');
  const [chartTitle, setChartTitle] = useState('Interactive Data Chart');
  const [loading, setLoading] = useState(false);
  const [nlLoading, setNlLoading] = useState(false);
  const [error, setError] = useState('');

  const columns = analysis.columns || [];
  const columnNames = useMemo(() => columns.map((item) => item.name), [columns]);

  const handleAnalyze = async (file) => {
    setLoading(true);
    setError('');

    try {
      const result = await analyzeCsv(file);
      setAnalysis(result);

      const firstSuggestion = result.suggested_charts?.[0];
      if (firstSuggestion) {
        setChartType(firstSuggestion.chart_type || 'bar');
        setSelectedX(firstSuggestion.x || '');
        setSelectedY(firstSuggestion.y || '');
        setChartTitle('Suggested Chart from Dataset');
      } else {
        setSelectedX(result.columns?.[0]?.name || '');
        setSelectedY(result.columns?.[1]?.name || '');
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to analyze file. Try another CSV.');
      setAnalysis({ columns: [], insights: [], suggested_charts: [], rows: [] });
    } finally {
      setLoading(false);
    }
  };

  const handleNaturalQuery = async (query) => {
    setNlLoading(true);
    setError('');

    try {
      const mapping = await queryChartNaturalLanguage(query, columnNames);
      setChartType(mapping.chart_type || 'bar');
      setSelectedX(mapping.x || '');
      setSelectedY(mapping.y || '');
      setChartTitle(mapping.title || 'Natural Language Chart');
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not map your query to a chart.');
    } finally {
      setNlLoading(false);
    }
  };

  const handleExportTxt = async () => {
    const text = await exportInsightsTxt(analysis.insights || []);
    downloadBlob(new Blob([text], { type: 'text/plain' }), 'insights-report.txt');
  };

  const handleExportPdf = async () => {
    const blob = await exportInsightsPdf(analysis.insights || []);
    downloadBlob(blob, 'insights-report.pdf');
  };

  return (
    <main className="app-shell">
      <header className="hero">
        <p className="eyebrow">InsightGen</p>
        <h1>AI-Powered Data Analysis Dashboard</h1>
        <p>
          Upload CSV datasets, auto-generate insights, and build charts from point-and-click
          controls or natural language prompts.
        </p>
      </header>

      {error && <div className="error-banner">{error}</div>}

      <section className="grid-layout">
        <SectionCard title="Upload">
          <FileUpload onAnalyze={handleAnalyze} loading={loading} />
          {loading && <Spinner />}
        </SectionCard>

        <SectionCard title="Columns">
          <ColumnsList columns={columns} />
        </SectionCard>

        <SectionCard
          title="Insights"
          action={
            <div className="action-row">
              <button
                className="ghost-btn"
                onClick={handleExportTxt}
                disabled={!analysis.insights?.length}
              >
                Export TXT
              </button>
              <button
                className="ghost-btn"
                onClick={handleExportPdf}
                disabled={!analysis.insights?.length}
              >
                Export PDF
              </button>
            </div>
          }
        >
          <InsightsPanel insights={analysis.insights} />
        </SectionCard>

        <SectionCard title="Charts">
          <div className="controls-grid">
            <label>
              Chart Type
              <select value={chartType} onChange={(event) => setChartType(event.target.value)}>
                <option value="bar">Bar</option>
                <option value="line">Line</option>
                <option value="pie">Pie</option>
              </select>
            </label>
            <label>
              X Column
              <select value={selectedX} onChange={(event) => setSelectedX(event.target.value)}>
                <option value="">Select column</option>
                {columnNames.map((name) => (
                  <option key={name} value={name}>
                    {name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Y Column
              <select
                value={selectedY}
                onChange={(event) => setSelectedY(event.target.value)}
                disabled={chartType === 'pie'}
              >
                <option value="">Select column</option>
                {columnNames.map((name) => (
                  <option key={name} value={name}>
                    {name}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <NaturalLanguageQuery
            onQuery={handleNaturalQuery}
            loading={nlLoading}
            disabled={!columnNames.length}
          />

          <ChartBuilder
            rows={analysis.rows}
            chartType={chartType}
            xColumn={selectedX}
            yColumn={selectedY}
            title={chartTitle}
          />
        </SectionCard>
      </section>
    </main>
  );
}
