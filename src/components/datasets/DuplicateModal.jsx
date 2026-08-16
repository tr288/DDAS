import React from 'react';

function DuplicateModal({ duplicateInfo, onDownloadAnyway, onViewExisting, onClose }) {
  if (!duplicateInfo) return null;

  const details = duplicateInfo.duplicateDetails || {};

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-dialog" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header-alert">
          <h3>
            <span>⚠️</span> Potential Duplicate Detected
          </h3>
          <button
            onClick={onClose}
            style={{ background: 'none', border: 'none', fontSize: '1.2rem', cursor: 'pointer', color: 'var(--color-text)' }}
            aria-label="Close modal"
          >
            ✕
          </button>
        </div>

        <div className="modal-body">
          <div className="alert-banner alert-banner-warning" style={{ marginBottom: '1rem' }}>
            <div>
              <strong>High Similarity Match Flagged ({duplicateInfo.similarityScore})</strong>
              <p style={{ fontSize: '0.82rem', marginTop: '0.2rem' }}>
                DDAS hash verification detected an existing copy of this dataset already downloaded within your institute.
              </p>
            </div>
          </div>

          <h4 style={{ color: 'var(--color-primary-navy)', marginBottom: '0.75rem', fontSize: '1.05rem' }}>
            {details.datasetName}
          </h4>

          <div className="details-grid">
            <div className="details-item">
              <label>Dataset Size</label>
              <span>{details.size}</span>
            </div>
            <div className="details-item">
              <label>Time Period</label>
              <span>{details.timePeriod}</span>
            </div>
            <div className="details-item">
              <label>Spatial Domain</label>
              <span>{details.spatialDomain}</span>
            </div>
            <div className="details-item">
              <label>Source / Provider</label>
              <span>{details.source}</span>
            </div>
          </div>

          <div style={{ backgroundColor: '#FAF9F5', border: '1px solid var(--color-accent-gold)', borderRadius: '4px', padding: '0.75rem', marginTop: '0.75rem' }}>
            <h5 style={{ color: 'var(--color-accent-gold)', textTransform: 'uppercase', fontSize: '0.72rem', letterSpacing: '0.5px', marginBottom: '0.3rem' }}>
              Existing Institutional Copy Record
            </h5>
            <div style={{ fontSize: '0.82rem', display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
              <div><strong>Downloaded By:</strong> {details.existingUser} ({details.userEmail})</div>
              <div><strong>Node Location:</strong> {details.location}</div>
              <div><strong>Timestamp:</strong> {details.timestamp}</div>
              <div><strong>Checksum:</strong> <code style={{ fontSize: '0.75rem', background: '#EAE8DF', padding: '1px 4px' }}>{details.checksum}</code></div>
            </div>
          </div>
        </div>

        <div className="modal-footer">
          <button type="button" className="btn btn-outline" onClick={onClose}>
            Cancel
          </button>
          <button type="button" className="btn btn-secondary" onClick={onViewExisting}>
            View Existing Location
          </button>
          <button type="button" className="btn btn-accent" onClick={onDownloadAnyway}>
            Download Anyway
          </button>
        </div>
      </div>
    </div>
  );
}

export default DuplicateModal;
