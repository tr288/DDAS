import React, { useState } from 'react';
import { compareAPI } from '../../services/api';

function FileCompareLab() {
  const [fileA, setFileA] = useState(null);
  const [fileB, setFileB] = useState(null);
  const [result, setResult] = useState(null);
  const [formats, setFormats] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  React.useEffect(() => {
    compareAPI.getSupportedFormats()
      .then(data => setFormats(data.supportedExtensions || []))
      .catch(() => {});
  }, []);

  const handleCompare = async (e) => {
    e.preventDefault();
    setError('');
    setResult(null);

    if (!fileA || !fileB) {
      setError('Please select two files to compare.');
      return;
    }

    setLoading(true);
    try {
      const data = await compareAPI.compareFiles(fileA, fileB);
      setResult(data);
    } catch (err) {
      setError(err.message || 'File comparison failed.');
    } finally {
      setLoading(false);
    }
  };

  const verdictClass = {
    exact_duplicate: 'badge-warning',
    near_duplicate: 'badge-gold',
    partial_overlap: 'badge-navy',
    unique: 'badge-success',
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <div className="page-header-title">
          <h1>Universal File Compare Lab</h1>
          <p>
            Novelty feature: compare CSV, TXT, PDF, ZIP, JSON and more using
            SHA-256 exact matching plus SimHash near-duplicate fingerprinting.
          </p>
        </div>
      </div>

      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <h3 className="card-title">Supported Formats</h3>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
          {(formats.length ? formats : ['.csv', '.txt', '.pdf', '.zip', '.json']).map(ext => (
            <span key={ext} className="badge badge-navy">{ext}</span>
          ))}
        </div>
      </div>

      <form onSubmit={handleCompare} className="card" style={{ marginBottom: '1.5rem' }}>
        {error && (
          <div className="alert-banner alert-banner-error" style={{ marginBottom: '1rem' }}>
            {error}
          </div>
        )}

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '1rem' }}>
          <div className="form-group">
            <label className="form-label">File A</label>
            <input
              type="file"
              className="form-input"
              accept=".csv,.txt,.pdf,.zip,.json,.tsv,.log,.md,.jsonl"
              onChange={(e) => setFileA(e.target.files?.[0] || null)}
            />
            {fileA && <small style={{ color: 'var(--color-text-muted)' }}>{fileA.name} ({Math.round(fileA.size / 1024)} KB)</small>}
          </div>

          <div className="form-group">
            <label className="form-label">File B</label>
            <input
              type="file"
              className="form-input"
              accept=".csv,.txt,.pdf,.zip,.json,.tsv,.log,.md,.jsonl"
              onChange={(e) => setFileB(e.target.files?.[0] || null)}
            />
            {fileB && <small style={{ color: 'var(--color-text-muted)' }}>{fileB.name} ({Math.round(fileB.size / 1024)} KB)</small>}
          </div>
        </div>

        <button type="submit" className="btn btn-primary" disabled={loading} style={{ marginTop: '1rem' }}>
          {loading ? 'Comparing fingerprints...' : 'Run Cross-Format Compare'}
        </button>
      </form>

      {result && (
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
            <h3 className="card-title" style={{ margin: 0 }}>Comparison Result</h3>
            <span className={`badge ${verdictClass[result.verdict] || 'badge-navy'}`}>
              {result.verdict.replace('_', ' ').toUpperCase()}
            </span>
          </div>

          <p style={{ marginTop: '0.75rem' }}>{result.summary}</p>

          <div className="stats-grid" style={{ marginTop: '1rem' }}>
            <div className="stat-card">
              <div className="stat-title">Similarity Score</div>
              <div className="stat-value">{result.similarityScore}%</div>
            </div>
            <div className="stat-card secondary">
              <div className="stat-title">Exact SHA-256 Match</div>
              <div className="stat-value">{result.exactMatch ? 'Yes' : 'No'}</div>
            </div>
          </div>

          <div className="details-grid" style={{ marginTop: '1.25rem' }}>
            <div className="details-item">
              <label>File A</label>
              <span>{result.fileA.filename} ({result.fileA.fileKind})</span>
              <span style={{ fontSize: '0.75rem', wordBreak: 'break-all' }}>SHA: {result.fileA.sha256}</span>
            </div>
            <div className="details-item">
              <label>File B</label>
              <span>{result.fileB.filename} ({result.fileB.fileKind})</span>
              <span style={{ fontSize: '0.75rem', wordBreak: 'break-all' }}>SHA: {result.fileB.sha256}</span>
            </div>
          </div>

          {result.lineDiffPreview?.length > 0 && (
            <div style={{ marginTop: '1.25rem' }}>
              <h4>Text Line Diff Preview</h4>
              <div className="table-container">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Line</th>
                      <th>File A</th>
                      <th>File B</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.lineDiffPreview.map(row => (
                      <tr key={row.lineNumber}>
                        <td>{row.lineNumber}</td>
                        <td>{row.fileA}</td>
                        <td>{row.fileB}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default FileCompareLab;
