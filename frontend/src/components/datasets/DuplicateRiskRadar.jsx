import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { dashboardAPI } from '../../services/api';

function DuplicateRiskRadar() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    dashboardAPI.getDuplicateRisk()
      .then(setItems)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="card" style={{ marginTop: '1.5rem' }}>
        <div className="state-container">
          <div className="spinner"></div>
          <p>Loading duplicate risk radar...</p>
        </div>
      </div>
    );
  }

  const topRisk = items.filter(item => item.hasExistingCopy).slice(0, 5);

  return (
    <div className="card" style={{ marginTop: '1.5rem' }}>
      <div className="card-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h3 className="card-title">Institute Duplicate Risk Radar</h3>
        <Link to="/datasets" className="btn btn-outline btn-sm">Browse All Datasets</Link>
      </div>
      <p style={{ color: 'var(--color-text-muted)', fontSize: '0.85rem', marginBottom: '1rem' }}>
        Datasets ranked by duplicate overlap risk across the institutional repository.
      </p>
      {topRisk.length === 0 ? (
        <p style={{ color: 'var(--color-text-muted)' }}>No high-risk duplicates detected.</p>
      ) : (
        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Dataset</th>
                <th>Risk Level</th>
                <th>Score</th>
                <th>Existing Copy</th>
              </tr>
            </thead>
            <tbody>
              {topRisk.map(item => (
                <tr key={item.id}>
                  <td>
                    <Link to={`/datasets/${item.slug}`} style={{ fontWeight: 600 }}>
                      {item.name}
                    </Link>
                  </td>
                  <td>
                    <span className={`badge ${item.riskLevel === 'Critical' ? 'badge-warning' : 'badge-gold'}`}>
                      {item.riskLevel}
                    </span>
                  </td>
                  <td>{item.riskScore}%</td>
                  <td style={{ fontSize: '0.8rem' }}>{item.existingUser || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default DuplicateRiskRadar;
