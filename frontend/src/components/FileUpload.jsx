import { useState } from 'react';

export default function FileUpload({ onAnalyze, loading }) {
  const [file, setFile] = useState(null);
  const [error, setError] = useState('');

  const handleSubmit = async (event) => {
    event.preventDefault();

    if (!file) {
      setError('Please choose a CSV file first.');
      return;
    }

    setError('');
    await onAnalyze(file);
  };

  return (
    <form className="upload-form" onSubmit={handleSubmit}>
      <label htmlFor="csv-file" className="upload-label">
        Upload CSV Dataset
      </label>
      <input
        id="csv-file"
        type="file"
        accept=".csv"
        onChange={(event) => setFile(event.target.files?.[0] || null)}
      />
      {error && <p className="error-text">{error}</p>}
      <button className="primary-btn" type="submit" disabled={loading}>
        {loading ? 'Analyzing...' : 'Analyze Dataset'}
      </button>
    </form>
  );
}
