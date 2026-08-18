import React from 'react';
import { Link } from 'react-router-dom';

function DatasetCard({ dataset }) {
  if (!dataset) return null;

  const datasetSlug = dataset.slug || dataset.id;

  return (
    <div className="card dataset-card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
      <div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '0.5rem', marginBottom: '0.5rem' }}>
          <h3 style={{ color: 'var(--color-primary-navy)', fontSize: '1.1rem', fontWeight: '600', lineHeight: '1.3' }}>
            {dataset.name}
          </h3>
          <span className="badge badge-navy" style={{ whiteSpace: 'nowrap' }}>
            {dataset.category}
          </span>
        </div>

        <p style={{ color: 'var(--color-text-muted)', fontSize: '0.85rem', marginBottom: '1rem', lineClamp: 2, display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden' }}>
          {dataset.description}
        </p>

        <div className="details-grid" style={{ gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.5rem', marginBottom: '1rem', fontSize: '0.8rem' }}>
          <div className="details-item" style={{ padding: '0.4rem 0.6rem' }}>
            <label>Size / Format</label>
            <span style={{ fontSize: '0.82rem' }}>{dataset.size} ({dataset.format})</span>
          </div>
          <div className="details-item" style={{ padding: '0.4rem 0.6rem' }}>
            <label>Time Period</label>
            <span style={{ fontSize: '0.82rem' }}>{dataset.timePeriod}</span>
          </div>
          <div className="details-item" style={{ padding: '0.4rem 0.6rem' }}>
            <label>Spatial Domain</label>
            <span style={{ fontSize: '0.82rem' }}>{dataset.spatialDomain}</span>
          </div>
          <div className="details-item" style={{ padding: '0.4rem 0.6rem' }}>
            <label>Source</label>
            <span style={{ fontSize: '0.82rem' }}>{dataset.source}</span>
          </div>
        </div>
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingTop: '0.75rem', borderTop: '1px solid var(--color-border)' }}>
        <div>
          {dataset.existingCopy?.hasCopy ? (
            <span className="badge badge-gold">⚠️ Existing Institute Copy</span>
          ) : (
            <span className="badge badge-success">✓ Clean Download</span>
          )}
        </div>
        <Link to={`/datasets/${datasetSlug}`} className="btn btn-primary btn-sm">
          View Details & Download
        </Link>
      </div>
    </div>
  );
}

export default DatasetCard;
