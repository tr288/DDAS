import React, { useState, useEffect } from 'react';
import DatasetCard from '../../components/datasets/DatasetCard';
import { datasetsAPI } from '../../services/api';

function Datasets() {
  const [datasets, setDatasets] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [selectedAvailability, setSelectedAvailability] = useState('All');
  
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchDatasets = async () => {
    try {
      setLoading(true);
      setError('');
      const data = await datasetsAPI.getAll({
        search: searchTerm,
        category: selectedCategory,
        availability: selectedAvailability,
      });
      setDatasets(data);
    } catch (err) {
      console.error('Error fetching datasets:', err);
      setError(err.message || 'Failed to retrieve datasets from repository.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDatasets();
  }, [selectedCategory, selectedAvailability]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchDatasets();
  };

  const handleResetFilters = () => {
    setSearchTerm('');
    setSelectedCategory('All');
    setSelectedAvailability('All');
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <div className="page-header-title">
          <h1>Institutional Dataset Repository</h1>
          <p>Search and inspect institutional research datasets equipped with DDAS duplication check</p>
        </div>
      </div>

      {/* Search & Filter Bar */}
      <form onSubmit={handleSearchSubmit} className="search-filter-bar">
        <div className="form-group" style={{ marginBottom: 0 }}>
          <label className="form-label">Search Datasets</label>
          <div className="input-with-button">
            <input
              type="text"
              className="form-input"
              placeholder="Search by dataset title, keywords, tags, or provider..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            <button type="submit" className="btn btn-primary">
              Search
            </button>
          </div>
        </div>

        <div className="form-group" style={{ marginBottom: 0 }}>
          <label className="form-label">Category</label>
          <select
            className="form-select"
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
          >
            <option value="All">All Categories</option>
            <option value="Meteorology">Meteorology</option>
            <option value="Computer Vision">Computer Vision</option>
            <option value="Remote Sensing">Remote Sensing</option>
            <option value="Genomics">Genomics</option>
            <option value="Economics & Finance">Economics & Finance</option>
          </select>
        </div>

        <div className="form-group" style={{ marginBottom: 0 }}>
          <label className="form-label">Availability</label>
          <select
            className="form-select"
            value={selectedAvailability}
            onChange={(e) => setSelectedAvailability(e.target.value)}
          >
            <option value="All">All Availability</option>
            <option value="Institutional Node">Institutional Node</option>
            <option value="Public Open Data">Public Open Data</option>
            <option value="Restricted Access">Restricted Access</option>
          </select>
        </div>
      </form>

      {/* Status States */}
      {loading && (
        <div className="state-container">
          <div className="spinner"></div>
          <p>Querying institutional dataset index...</p>
        </div>
      )}

      {error && !loading && (
        <div className="alert-banner alert-banner-error" style={{ justifyContent: 'space-between' }}>
          <span>{error}</span>
          <button className="btn btn-outline btn-sm" onClick={fetchDatasets}>
            Retry Search
          </button>
        </div>
      )}

      {!loading && !error && datasets.length === 0 && (
        <div className="state-container card">
          <h3>No Datasets Found</h3>
          <p style={{ marginTop: '0.25rem' }}>No datasets matched your search filters: "{searchTerm}"</p>
          <button className="btn btn-secondary btn-sm" style={{ marginTop: '1rem' }} onClick={handleResetFilters}>
            Reset All Filters
          </button>
        </div>
      )}

      {/* Datasets Grid */}
      {!loading && !error && datasets.length > 0 && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(360px, 1fr))', gap: '1.25rem' }}>
          {datasets.map(dataset => (
            <DatasetCard key={dataset.id} dataset={dataset} />
          ))}
        </div>
      )}
    </div>
  );
}

export default Datasets;
