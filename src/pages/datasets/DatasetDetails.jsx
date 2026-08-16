import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { datasetsAPI, downloadsAPI } from '../../services/api';
import DuplicateModal from '../../components/datasets/DuplicateModal';

function DatasetDetails() {
  const { slug } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();

  const [dataset, setDataset] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Core DDAS Duplicate Detection Workflow States
  const [isCheckingDuplicate, setIsCheckingDuplicate] = useState(false);
  const [duplicateAlertData, setDuplicateAlertData] = useState(null);
  const [downloadSuccessMessage, setDownloadSuccessMessage] = useState('');
  const [downloadAnywayNotice, setDownloadAnywayNotice] = useState('');

  useEffect(() => {
    const fetchDatasetDetails = async () => {
      try {
        setLoading(true);
        setError('');
        const data = await datasetsAPI.getById(slug);
        setDataset(data);
      } catch (err) {
        console.error('Error fetching dataset details:', err);
        setError(err.message || 'Dataset not found.');
      } finally {
        setLoading(false);
      }
    };

    fetchDatasetDetails();
  }, [slug]);

  /**
   * CORE DDAS DOWNLOAD WORKFLOW INITIATOR
   * Calls downloadsAPI.checkDuplication -> receives backend result -> triggers Modal OR Direct Download
   */
  const handleInitiateDownload = async () => {
    setIsCheckingDuplicate(true);
    setDownloadSuccessMessage('');
    setDownloadAnywayNotice('');
    setDuplicateAlertData(null);

    try {
      // Step 1: Call duplicate check endpoint
      const checkResult = await downloadsAPI.checkDuplication(slug, user);

      if (checkResult.isDuplicate) {
        // Step 2A: Duplicate Detected -> Open Gold Duplicate Alert Modal
        setDuplicateAlertData(checkResult);
      } else {
        // Step 2B: No Duplicate -> Proceed with direct download
        await downloadsAPI.recordDownload(slug, user, 'Downloaded');
        setDownloadSuccessMessage('✓ No existing duplicate found in institute repository. Download started successfully!');
      }
    } catch (err) {
      console.error('Error during duplication check:', err);
      setError(err.message || 'Failed to complete duplication verification check.');
    } finally {
      setIsCheckingDuplicate(false);
    }
  };

  /**
   * Handle "Download Anyway" action from Duplicate Modal
   */
  const handleDownloadAnyway = async () => {
    try {
      await downloadsAPI.recordDownload(slug, user, 'Downloaded anyway');
      setDuplicateAlertData(null);
      setDownloadAnywayNotice('⚠️ Download forced ("Downloaded Anyway"). An alert entry has been logged in institutional compliance record.');
    } catch (err) {
      console.error('Error recording download anyway:', err);
    }
  };

  /**
   * Handle "View Existing Dataset" action from Duplicate Modal
   */
  const handleViewExisting = () => {
    setDuplicateAlertData(null);
    navigate('/downloads');
  };

  if (loading) {
    return (
      <div className="page-container state-container">
        <div className="spinner"></div>
        <p>Loading complete dataset metadata & checksum index...</p>
      </div>
    );
  }

  if (error || !dataset) {
    return (
      <div className="page-container">
        <div className="alert-banner alert-banner-error">
          <span>{error || 'Dataset details unavailable.'}</span>
        </div>
        <Link to="/datasets" className="btn btn-outline btn-sm">
          ← Back to Datasets Catalog
        </Link>
      </div>
    );
  }

  return (
    <div className="page-container">
      {/* Page Header */}
      <div className="page-header">
        <div className="page-header-title">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.25rem' }}>
            <Link to="/datasets" style={{ fontSize: '0.85rem', color: 'var(--color-text-muted)' }}>
              ← Datasets Repository
            </Link>
          </div>
          <h1>{dataset.name}</h1>
          <p>Institutional Data Catalog Item | Domain: {dataset.category}</p>
        </div>

        <div>
          <button
            onClick={handleInitiateDownload}
            className="btn btn-primary"
            disabled={isCheckingDuplicate}
            style={{ padding: '0.65rem 1.25rem', fontSize: '0.95rem' }}
          >
            {isCheckingDuplicate ? '⚡ Checking DDAS Duplication...' : '⬇️ Download Dataset'}
          </button>
        </div>
      </div>

      {/* Checking Duplication Banner */}
      {isCheckingDuplicate && (
        <div className="alert-banner alert-banner-info">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <div className="spinner" style={{ width: '20px', height: '20px', margin: 0, borderWidth: '2px' }}></div>
            <span>Contacting DDAS Service: Performing SHA-256 Checksum Hash & Spatial-Temporal Duplication Check...</span>
          </div>
        </div>
      )}

      {/* Success Notification Banners */}
      {downloadSuccessMessage && (
        <div className="alert-banner alert-banner-success">
          <span>{downloadSuccessMessage}</span>
          <Link to="/downloads" className="btn btn-sm btn-outline" style={{ borderColor: 'var(--color-success)', color: 'var(--color-success)' }}>
            View in My Downloads
          </Link>
        </div>
      )}

      {downloadAnywayNotice && (
        <div className="alert-banner alert-banner-warning">
          <span>{downloadAnywayNotice}</span>
          <Link to="/downloads" className="btn btn-sm btn-outline" style={{ borderColor: 'var(--color-accent-gold)', color: 'var(--color-accent-gold)' }}>
            View Download Record
          </Link>
        </div>
      )}

      {/* Main Metadata Display */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '1.5rem', marginTop: '1rem' }}>
        {/* Left Column: Description & Metadata */}
        <div>
          <div className="card">
            <h3 className="card-title" style={{ marginBottom: '0.75rem' }}>Dataset Overview</h3>
            <p style={{ color: 'var(--color-text)', lineHeight: '1.6', fontSize: '0.95rem' }}>
              {dataset.description}
            </p>
          </div>

          <div className="card">
            <h3 className="card-title" style={{ marginBottom: '1rem' }}>Detailed Specification & Hashes</h3>
            <div className="details-grid">
              <div className="details-item">
                <label>File Size</label>
                <span>{dataset.size}</span>
              </div>
              <div className="details-item">
                <label>File Formats</label>
                <span>{dataset.format}</span>
              </div>
              <div className="details-item">
                <label>Temporal Period</label>
                <span>{dataset.timePeriod}</span>
              </div>
              <div className="details-item">
                <label>Spatial Domain Bounds</label>
                <span>{dataset.spatialDomain}</span>
              </div>
              <div className="details-item">
                <label>Data Provider / Source</label>
                <span>{dataset.source}</span>
              </div>
              <div className="details-item">
                <label>Access Tier</label>
                <span>{dataset.availability}</span>
              </div>
              <div className="details-item" style={{ gridColumn: 'span 2' }}>
                <label>Checksum (SHA-256 Hash)</label>
                <span style={{ fontSize: '0.78rem', fontFamily: 'monospace' }}>{dataset.checksum}</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Existing Copy Status Card */}
        <div>
          <div className="card" style={{ borderLeft: dataset.existingCopy?.hasCopy ? '4px solid var(--color-accent-gold)' : '4px solid var(--color-secondary-sage)' }}>
            <h3 className="card-title" style={{ fontSize: '1rem', marginBottom: '0.75rem' }}>
              Institutional Copy Status
            </h3>

            {dataset.existingCopy?.hasCopy ? (
              <div>
                <span className="badge badge-gold" style={{ marginBottom: '0.75rem' }}>
                  ⚠️ Active Copy in Institute
                </span>
                <p style={{ fontSize: '0.85rem', color: 'var(--color-text-muted)', marginBottom: '0.75rem' }}>
                  This dataset has already been fetched by a researcher in your institute.
                </p>

                <div style={{ backgroundColor: 'var(--color-table-even)', padding: '0.75rem', border: '1px solid var(--color-border)', borderRadius: '4px', fontSize: '0.82rem', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                  <div><strong>Downloaded By:</strong> {dataset.existingCopy.downloadedBy}</div>
                  <div><strong>Email:</strong> {dataset.existingCopy.userEmail}</div>
                  <div><strong>Server Node Location:</strong> {dataset.existingCopy.location}</div>
                  <div><strong>Download Timestamp:</strong> {dataset.existingCopy.timestamp}</div>
                  <div><strong>Hash Match Score:</strong> {dataset.existingCopy.similarityScore}%</div>
                </div>

                <div style={{ marginTop: '1rem' }}>
                  <button
                    onClick={handleInitiateDownload}
                    className="btn btn-accent btn-block btn-sm"
                    disabled={isCheckingDuplicate}
                  >
                    Check Duplication & Request Access
                  </button>
                </div>
              </div>
            ) : (
              <div>
                <span className="badge badge-success" style={{ marginBottom: '0.75rem' }}>
                  ✓ No Institute Copy Found
                </span>
                <p style={{ fontSize: '0.85rem', color: 'var(--color-text-muted)', marginBottom: '1rem' }}>
                  No existing copy found on campus storage nodes. Downloading will create a new institutional cache entry.
                </p>
                <button
                  onClick={handleInitiateDownload}
                  className="btn btn-primary btn-block btn-sm"
                  disabled={isCheckingDuplicate}
                >
                  Download Dataset Now
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* CORE DDAS DUPLICATE MODAL */}
      <DuplicateModal
        duplicateInfo={duplicateAlertData}
        onDownloadAnyway={handleDownloadAnyway}
        onViewExisting={handleViewExisting}
        onClose={() => setDuplicateAlertData(null)}
      />
    </div>
  );
}

export default DatasetDetails;
