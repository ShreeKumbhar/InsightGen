export default function Spinner() {
  return (
    <div className="spinner-wrap" role="status" aria-label="Loading">
      <span className="spinner" />
      <p>Crunching data and generating insights...</p>
    </div>
  );
}
