import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Cell,
} from 'recharts';

const PIE_COLORS = ['#136f63', '#f4a259', '#2f3c7e', '#ef5b5b', '#9c89b8', '#6c757d'];

function aggregateData(rows, x, y, chartType) {
  if (!rows?.length || !x) {
    return [];
  }

  if (chartType === 'pie') {
    const counts = rows.reduce((acc, row) => {
      const label = String(row[x] ?? 'Unknown');
      acc[label] = (acc[label] || 0) + 1;
      return acc;
    }, {});

    return Object.entries(counts).map(([name, value]) => ({ name, value }));
  }

  if (!y) {
    return rows.map((row) => ({ name: String(row[x]), value: 1 }));
  }

  const grouped = rows.reduce((acc, row) => {
    const key = String(row[x] ?? 'Unknown');
    const numericVal = Number(row[y]);
    if (!Number.isNaN(numericVal)) {
      acc[key] = (acc[key] || 0) + numericVal;
    }
    return acc;
  }, {});

  return Object.entries(grouped).map(([name, value]) => ({ name, value }));
}

export default function ChartBuilder({ rows, chartType, xColumn, yColumn, title }) {
  const data = aggregateData(rows, xColumn, yColumn, chartType);

  if (!rows?.length) {
    return <p className="placeholder-text">Analyze data to build charts.</p>;
  }

  if (!xColumn) {
    return <p className="placeholder-text">Select an X-axis column to render a chart.</p>;
  }

  return (
    <div className="chart-wrapper">
      <h3>{title}</h3>
      <ResponsiveContainer width="100%" height={360}>
        {chartType === 'line' ? (
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="value" stroke="#136f63" strokeWidth={3} />
          </LineChart>
        ) : chartType === 'pie' ? (
          <PieChart>
            <Tooltip />
            <Legend />
            <Pie data={data} dataKey="value" nameKey="name" outerRadius={120} label>
              {data.map((entry, index) => (
                <Cell key={`${entry.name}-${index}`} fill={PIE_COLORS[index % PIE_COLORS.length]} />
              ))}
            </Pie>
          </PieChart>
        ) : (
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="value" fill="#f4a259" radius={[8, 8, 0, 0]} />
          </BarChart>
        )}
      </ResponsiveContainer>
    </div>
  );
}
