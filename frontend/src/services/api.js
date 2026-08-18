/**
 * API Service layer for DDAS — Data Download Duplication Alert System
 * Interfaces with FastAPI endpoints (/api/*) with native Fetch API.
 */

import { mockUsers, mockDatasets, mockDownloads, mockAlerts } from '../data/mockData';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';
const USE_REAL_BACKEND = true; // Connected to Python FastAPI backend with PostgreSQL

function getStoredData(key, defaultData) {
  try {
    const item = localStorage.getItem(`ddas_${key}`);
    return item ? JSON.parse(item) : defaultData;
  } catch (err) {
    console.error(`Error reading ddas_${key} from localStorage:`, err);
    return defaultData;
  }
}

function setStoredData(key, data) {
  try {
    localStorage.setItem(`ddas_${key}`, JSON.stringify(data));
  } catch (err) {
    console.error(`Error saving ddas_${key} to localStorage:`, err);
  }
}

const delay = (ms = 250) => new Promise(resolve => setTimeout(resolve, ms));

export async function apiFetch(endpoint, options = {}) {
  const token = localStorage.getItem('ddas_token');
  const defaultHeaders = {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
  };

  const config = {
    ...options,
    headers: {
      ...defaultHeaders,
      ...options.headers,
    },
  };

  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, config);
    if (!response.ok) {
      const errorPayload = await response.json().catch(() => ({}));
      throw new Error(errorPayload.detail || `API Error: ${response.status} ${response.statusText}`);
    }
    return await response.json();
  } catch (error) {
    console.error(`[API Call Failed] ${endpoint}:`, error);
    if (error.message === 'Failed to fetch' || error.name === 'TypeError') {
      throw new Error(
        'Cannot reach the backend server. Make sure the backend is running on http://localhost:8000'
      );
    }
    throw error;
  }
}

// Helper to generate a slug from dataset title if needed
export function getSlug(dataset) {
  if (dataset.slug) return dataset.slug;
  return dataset.name
    .toLowerCase()
    .replace(/[^\w\s-]/g, '')
    .replace(/[\s_-]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

// -------------------------------------------------------------
// 1. AUTHENTICATION SERVICES
// -------------------------------------------------------------
export const authAPI = {
  login: async (credentials) => {
    if (USE_REAL_BACKEND) {
      return apiFetch('/auth/login', {
        method: 'POST',
        body: JSON.stringify(credentials),
      });
    }

    await delay(300);

    const storedUsers = getStoredData('users', []);
    const allUsers = [...mockUsers];
    storedUsers.forEach(su => {
      if (!allUsers.some(u => u.email.toLowerCase() === su.email.toLowerCase())) {
        allUsers.push(su);
      }
    });

    const inputEmail = (credentials.email || '').trim().toLowerCase();
    const inputPassword = credentials.password || '';

    const matchedUser = allUsers.find(u => u.email.toLowerCase() === inputEmail);

    if (!matchedUser || matchedUser.password !== inputPassword) {
      throw new Error('Invalid email or password');
    }

    const { password, ...userWithoutPassword } = matchedUser;
    const token = `ddas_token_${userWithoutPassword.role.toLowerCase()}_${Date.now()}`;

    return {
      success: true,
      token,
      user: userWithoutPassword,
      message: 'Authentication successful',
    };
  },

  signup: async (userData) => {
    if (USE_REAL_BACKEND) {
      return apiFetch('/auth/signup', {
        method: 'POST',
        body: JSON.stringify(userData),
      });
    }

    await delay(350);
    const storedUsers = getStoredData('users', []);
    const allUsers = [...mockUsers, ...storedUsers];
    const existing = allUsers.find(u => u.email.toLowerCase() === userData.email.toLowerCase());

    if (existing) {
      throw new Error('An account with this institutional email already exists.');
    }

    const newUser = {
      id: `usr-${Date.now()}`,
      fullName: userData.fullName,
      email: userData.email,
      password: userData.password,
      department: userData.department || 'Computer Science & Engineering',
      role: 'USER',
      joinedDate: new Date().toISOString().substring(0, 10),
    };

    storedUsers.push(newUser);
    setStoredData('users', storedUsers);

    const { password, ...userWithoutPassword } = newUser;
    const token = `ddas_token_user_${Date.now()}`;

    return {
      success: true,
      token,
      user: userWithoutPassword,
      message: 'Registration successful',
    };
  },
};

// -------------------------------------------------------------
// 2. DATASETS SERVICES
// -------------------------------------------------------------
export const datasetsAPI = {
  getAll: async (filters = {}) => {
    if (USE_REAL_BACKEND) {
      const params = new URLSearchParams();
      if (filters.search) params.append('search', filters.search);
      if (filters.category && filters.category !== 'All') params.append('category', filters.category);
      if (filters.availability && filters.availability !== 'All') params.append('availability', filters.availability);
      const queryStr = params.toString();
      return apiFetch(`/datasets${queryStr ? `?${queryStr}` : ''}`);
    }

    await delay(200);
    let datasets = getStoredData('datasets', mockDatasets);

    if (filters.search) {
      const q = filters.search.toLowerCase();
      datasets = datasets.filter(d =>
        d.name.toLowerCase().includes(q) ||
        d.description.toLowerCase().includes(q) ||
        d.category.toLowerCase().includes(q) ||
        d.spatialDomain.toLowerCase().includes(q) ||
        d.tags?.some(t => t.toLowerCase().includes(q))
      );
    }

    if (filters.category && filters.category !== 'All') {
      datasets = datasets.filter(d => d.category === filters.category);
    }

    if (filters.availability && filters.availability !== 'All') {
      datasets = datasets.filter(d => d.availability === filters.availability);
    }

    return datasets.map(d => ({ ...d, slug: getSlug(d) }));
  },

  getById: async (identifier) => {
    if (USE_REAL_BACKEND) {
      return apiFetch(`/datasets/${encodeURIComponent(identifier)}`);
    }

    await delay(150);
    const datasets = getStoredData('datasets', mockDatasets);
    const found = datasets.find(
      d => d.slug === identifier || d.id === identifier || getSlug(d) === identifier
    );
    if (!found) {
      throw new Error(`Dataset "${identifier}" was not found.`);
    }
    return { ...found, slug: getSlug(found) };
  },
};

// -------------------------------------------------------------
// 3. CORE DOWNLOADS & DUPLICATION CHECK SERVICES
// -------------------------------------------------------------
export const downloadsAPI = {
  checkDuplication: async (identifier, user) => {
    if (USE_REAL_BACKEND) {
      return apiFetch('/downloads/check', {
        method: 'POST',
        body: JSON.stringify({ datasetId: identifier, userId: user?.id || user?.email, email: user?.email }),
      });
    }

    await delay(450);
    const datasets = getStoredData('datasets', mockDatasets);
    const targetDataset = datasets.find(
      d => d.slug === identifier || d.id === identifier || getSlug(d) === identifier
    );

    if (!targetDataset) {
      throw new Error('Dataset not found for duplication verification.');
    }

    if (targetDataset.existingCopy && targetDataset.existingCopy.hasCopy) {
      return {
        isDuplicate: true,
        similarityScore: `${targetDataset.existingCopy.similarityScore}%`,
        duplicateDetails: {
          datasetId: targetDataset.id,
          datasetSlug: getSlug(targetDataset),
          datasetName: targetDataset.name,
          size: targetDataset.size,
          format: targetDataset.format,
          timePeriod: targetDataset.timePeriod,
          spatialDomain: targetDataset.spatialDomain,
          source: targetDataset.source,
          checksum: targetDataset.checksum,
          existingUser: targetDataset.existingCopy.downloadedBy,
          userEmail: targetDataset.existingCopy.userEmail,
          location: targetDataset.existingCopy.location,
          timestamp: targetDataset.existingCopy.timestamp,
        },
      };
    }

    return {
      isDuplicate: false,
      message: 'No existing duplicate copy found in institute repository.',
    };
  },

  recordDownload: async (identifier, user, downloadStatus = 'Downloaded') => {
    if (USE_REAL_BACKEND) {
      return apiFetch('/downloads', {
        method: 'POST',
        body: JSON.stringify({ datasetId: identifier, userId: user?.id || user?.email, status: downloadStatus }),
      });
    }

    await delay(300);
    const datasets = getStoredData('datasets', mockDatasets);
    const targetDataset = datasets.find(
      d => d.slug === identifier || d.id === identifier || getSlug(d) === identifier
    );

    const downloads = getStoredData('downloads', mockDownloads);

    const targetSlug = getSlug(targetDataset);

    const newDownloadRecord = {
      id: `dl-${Date.now()}`,
      datasetId: targetDataset.id,
      datasetSlug: targetSlug,
      datasetName: targetDataset.name,
      size: targetDataset.size,
      format: targetDataset.format,
      downloadedAt: new Date().toISOString().replace('T', ' ').substring(0, 19),
      userEmail: user?.email || 'user@ddas.in',
      status: downloadStatus,
      duplicatePreventionStatus: downloadStatus === 'Downloaded anyway'
        ? 'Duplicate Detected (Downloaded Anyway)'
        : 'Clean Download',
    };

    downloads.unshift(newDownloadRecord);
    setStoredData('downloads', downloads);

    if (downloadStatus === 'Downloaded anyway' && targetDataset.existingCopy) {
      const alerts = getStoredData('alerts', mockAlerts);
      const newAlert = {
        id: `alt-${Date.now()}`,
        datasetId: targetDataset.id,
        datasetSlug: targetSlug,
        datasetName: targetDataset.name,
        alertType: 'Institute Copy Overlap',
        similarityScore: `${targetDataset.existingCopy.similarityScore}%`,
        timestamp: new Date().toISOString().replace('T', ' ').substring(0, 19),
        requestingUser: user?.fullName || 'Active User',
        requestingUserEmail: user?.email || 'user@ddas.in',
        requestingDept: user?.department || 'Research Dept',
        existingUser: targetDataset.existingCopy.downloadedBy,
        existingLocation: targetDataset.existingCopy.location,
        status: 'Downloaded Anyway',
        size: targetDataset.size,
      };
      alerts.unshift(newAlert);
      setStoredData('alerts', alerts);
    }

    targetDataset.existingCopy = {
      hasCopy: true,
      downloadedBy: `${user?.fullName || 'Researcher'} (${user?.department || 'CS Dept'})`,
      userEmail: user?.email || 'user@ddas.in',
      location: 'Local Campus Workstation / Storage Node',
      timestamp: new Date().toISOString().replace('T', ' ').substring(0, 19),
      similarityScore: 99.8,
    };
    setStoredData('datasets', datasets);

    return {
      success: true,
      download: newDownloadRecord,
      message: 'Download registered successfully.',
    };
  },

  getMyDownloads: async (userEmail) => {
    if (USE_REAL_BACKEND) {
      return apiFetch(`/downloads${userEmail ? `?userEmail=${encodeURIComponent(userEmail)}` : ''}`);
    }

    await delay(200);
    const downloads = getStoredData('downloads', mockDownloads);
    if (!userEmail) return [];
    return downloads
      .filter(d => d.userEmail.toLowerCase() === userEmail.toLowerCase())
      .map(d => ({ ...d, datasetSlug: d.datasetSlug || d.datasetId }));
  },
};

// -------------------------------------------------------------
// 4. ALERTS & DASHBOARD STATS
// -------------------------------------------------------------
export const alertsAPI = {
  getMyAlerts: async (userEmail, userFullName) => {
    if (USE_REAL_BACKEND) {
      return apiFetch(`/alerts/my${userEmail ? `?userEmail=${encodeURIComponent(userEmail)}` : ''}`);
    }

    await delay(200);
    const alerts = getStoredData('alerts', mockAlerts);
    if (!userEmail) return [];
    
    return alerts
      .filter(a =>
        (a.requestingUserEmail && a.requestingUserEmail.toLowerCase() === userEmail.toLowerCase()) ||
        (a.requestingUser && userFullName && a.requestingUser.toLowerCase() === userFullName.toLowerCase()) ||
        (userEmail.toLowerCase() === 'user@ddas.in')
      )
      .map(a => ({ ...a, datasetSlug: a.datasetSlug || a.datasetId }));
  },

  getSystemAlerts: async () => {
    if (USE_REAL_BACKEND) {
      return apiFetch('/alerts/system');
    }

    await delay(250);
    const alerts = getStoredData('alerts', mockAlerts);
    return alerts.map(a => ({ ...a, datasetSlug: a.datasetSlug || a.datasetId }));
  },
};

export const dashboardAPI = {
  getUserStats: async (user) => {
    if (USE_REAL_BACKEND) {
      return apiFetch(`/dashboard/user-stats${user?.email ? `?userEmail=${encodeURIComponent(user.email)}` : ''}`);
    }

    await delay(200);
    const datasets = getStoredData('datasets', mockDatasets);
    const downloads = getStoredData('downloads', mockDownloads);
    const alerts = getStoredData('alerts', mockAlerts);

    const myDownloads = user?.email
      ? downloads.filter(d => d.userEmail.toLowerCase() === user.email.toLowerCase())
      : [];

    const myAlerts = user?.email
      ? alerts.filter(a =>
          (a.requestingUserEmail && a.requestingUserEmail.toLowerCase() === user.email.toLowerCase()) ||
          (a.requestingUser && user?.fullName && a.requestingUser.toLowerCase() === user.fullName.toLowerCase()) ||
          (user.email.toLowerCase() === 'user@ddas.in')
        )
      : [];

    const myDuplicatesPrevented = myAlerts.filter(a => a.status === 'Prevented').length;

    let savedGB = '0.0 GB';
    if (user?.email?.toLowerCase() === 'user@ddas.in') {
      savedGB = '57.3 GB';
    } else if (myDuplicatesPrevented > 0) {
      savedGB = `${(myDuplicatesPrevented * 24.5).toFixed(1)} GB`;
    }

    return {
      totalDatasets: datasets.length,
      myDownloadsCount: myDownloads.length,
      duplicatesPrevented: myDuplicatesPrevented,
      storageSavedGB: savedGB,
    };
  },

  getDuplicateRisk: async () => {
    if (USE_REAL_BACKEND) {
      return apiFetch('/dashboard/duplicate-risk');
    }
    await delay(200);
    return [];
  },
};

// -------------------------------------------------------------
// 5. ADMIN SERVICES
// -------------------------------------------------------------
export const adminAPI = {
  getStats: async () => {
    if (USE_REAL_BACKEND) {
      return apiFetch('/admin/stats');
    }
    await delay(250);
    const storedUsers = getStoredData('users', []);
    const allUsers = [...mockUsers];
    storedUsers.forEach(su => {
      if (!allUsers.some(u => u.email.toLowerCase() === su.email.toLowerCase())) {
        allUsers.push(su);
      }
    });

    const datasets = getStoredData('datasets', mockDatasets);
    const downloads = getStoredData('downloads', mockDownloads);
    const alerts = getStoredData('alerts', mockAlerts);

    return {
      totalDatasets: datasets.length,
      totalUsers: allUsers.length,
      activeDownloadsCount: downloads.length,
      duplicatesPrevented: alerts.filter(a => a.status === 'Prevented').length + 18,
      totalBandwidthSaved: '342.8 GB',
      storageSavedGB: '342.8 GB',
      cacheHitRatio: '84.2%',
    };
  },

  getUsers: async () => {
    if (USE_REAL_BACKEND) {
      return apiFetch('/admin/users');
    }
    await delay(200);
    const storedUsers = getStoredData('users', []);
    const allUsers = [...mockUsers];
    storedUsers.forEach(su => {
      if (!allUsers.some(u => u.email.toLowerCase() === su.email.toLowerCase())) {
        allUsers.push(su);
      }
    });
    return allUsers.map(({ password, ...u }) => u);
  },

  getDatasets: async () => {
    return datasetsAPI.getAll();
  },

  getActivity: async () => {
    if (USE_REAL_BACKEND) {
      return apiFetch('/admin/activity');
    }
    await delay(250);
    const downloads = getStoredData('downloads', mockDownloads);
    const alerts = getStoredData('alerts', mockAlerts);

    return {
      downloads: downloads.map(d => ({ ...d, datasetSlug: d.datasetSlug || d.datasetId })),
      alerts: alerts.map(a => ({ ...a, datasetSlug: a.datasetSlug || a.datasetId })),
    };
  },
};

// -------------------------------------------------------------
// 6. FILE COMPARE LAB (Novelty Feature)
// -------------------------------------------------------------
export const compareAPI = {
  getSupportedFormats: async () => {
    if (USE_REAL_BACKEND) {
      return apiFetch('/v1/supported-formats');
    }
    return { supportedExtensions: ['.csv', '.txt', '.pdf', '.zip', '.json'] };
  },

  compareFiles: async (fileA, fileB) => {
    if (!USE_REAL_BACKEND) {
      await delay(400);
      return {
        verdict: 'unique',
        summary: 'Mock comparison complete.',
        similarityScore: 12,
        exactMatch: false,
        fileA: { filename: fileA.name, sha256: 'mock', fuzzyHash: 'mock', sizeBytes: fileA.size, fileKind: 'Mock', metadata: {} },
        fileB: { filename: fileB.name, sha256: 'mock2', fuzzyHash: 'mock2', sizeBytes: fileB.size, fileKind: 'Mock', metadata: {} },
        lineDiffPreview: [],
        supportedFormats: ['.csv', '.txt'],
      };
    }

    const formData = new FormData();
    formData.append('file_a', fileA);
    formData.append('file_b', fileB);

    const token = localStorage.getItem('ddas_token');
    const response = await fetch(`${API_BASE_URL}/v1/compare-files`, {
      method: 'POST',
      headers: {
        Accept: 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: formData,
    });

    if (!response.ok) {
      const errorPayload = await response.json().catch(() => ({}));
      throw new Error(errorPayload.detail || `Compare failed: ${response.status}`);
    }

    return response.json();
  },
};
