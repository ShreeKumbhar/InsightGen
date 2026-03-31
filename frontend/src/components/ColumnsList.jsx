export default function ColumnsList({ columns = [] }) {
  if (!columns.length) {
    return <p className="placeholder-text">Column metadata will appear here after analysis.</p>;
  }

  return (
    <ul className="column-list">
      {columns.map((column) => (
        <li key={column.name}>
          <strong>{column.name}</strong>
          <span>{column.kind}</span>
          <span>Missing: {column.missing_values}</span>
        </li>
      ))}
    </ul>
  );
}
