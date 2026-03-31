export default function InsightsPanel({ insights = [] }) {
  if (!insights.length) {
    return <p className="placeholder-text">Upload a CSV file to see generated insights.</p>;
  }

  return (
    <div className="insight-grid">
      {insights.map((insight, index) => (
        <article key={`${insight}-${index}`} className="insight-card">
          <h3>Insight {index + 1}</h3>
          <p>{insight}</p>
        </article>
      ))}
    </div>
  );
}
