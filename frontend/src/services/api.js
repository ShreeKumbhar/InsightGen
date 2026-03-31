import axios from 'axios';

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000',
});

export async function analyzeCsv(file) {
  const formData = new FormData();
  formData.append('file', file);

  const { data } = await api.post('/analyze', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });

  return data;
}

export async function queryChartNaturalLanguage(query, columns) {
  const { data } = await api.post('/query-chart', {
    query,
    available_columns: columns,
  });

  return data;
}

export async function exportInsightsTxt(insights) {
  const { data } = await api.post('/export-insights/txt', insights, {
    headers: { 'Content-Type': 'application/json' },
  });

  return data;
}

export async function exportInsightsPdf(insights) {
  const response = await api.post('/export-insights/pdf', insights, {
    headers: { 'Content-Type': 'application/json' },
    responseType: 'blob',
  });

  return response.data;
}
