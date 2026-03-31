import { useState } from 'react';

export default function NaturalLanguageQuery({ onQuery, loading, disabled }) {
  const [query, setQuery] = useState('');

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!query.trim()) {
      return;
    }
    await onQuery(query.trim());
  };

  return (
    <form className="nl-query-form" onSubmit={handleSubmit}>
      <label htmlFor="nl-query">Natural Language Chart Query</label>
      <div className="nl-row">
        <input
          id="nl-query"
          type="text"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Example: Show sales by region"
          disabled={disabled || loading}
        />
        <button type="submit" className="secondary-btn" disabled={disabled || loading}>
          {loading ? 'Processing...' : 'Apply'}
        </button>
      </div>
    </form>
  );
}
