

const API_BASE = import.meta.env.VITE_API_BASE_URL;

if (!API_BASE) {
  throw new Error('VITE_API_BASE_URL is not configured');
}


async function request(endpoint, options = {}) {
  const token = localStorage.getItem('access_token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const config = {
    ...options,
    headers,
  };

  const response = await fetch(`${API_BASE}${endpoint}`, config);

  if (response.status === 401 && !endpoint.includes('/auth/login') && !endpoint.includes('/auth/refresh-token')) {
    // Attempt refresh token
    const refreshToken = localStorage.getItem('refresh_token');
    if (refreshToken) {
      try {
        const refreshRes = await fetch(`${API_BASE}/auth/refresh-token`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ refresh_token: refreshToken }),
        });
        if (refreshRes.ok) {
          const tokenData = await refreshRes.json();
          localStorage.setItem('access_token', tokenData.access_token);
          localStorage.setItem('refresh_token', tokenData.refresh_token);
          // Retry original request with new token
          headers['Authorization'] = `Bearer ${tokenData.access_token}`;
          const retryRes = await fetch(`${API_BASE}${endpoint}`, { ...options, headers });
          if (!retryRes.ok) {
            const err = await retryRes.json().catch(() => ({}));
            throw new Error(err.detail || 'API request failed');
          }
          return retryRes.json();
        }
      } catch (e) {
        // Fall through to logout
      }
    }
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    window.location.href = '/login';
    throw new Error('Unauthorized');
  }

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || 'API request failed');
  }

  return response.json();
}

export const api = {
  // Auth & User Management
  login: (data) => request('/auth/login', { method: 'POST', body: JSON.stringify(data) }),
  register: (data) => request('/auth/register', { method: 'POST', body: JSON.stringify(data) }),
  refreshToken: (data) => request('/auth/refresh-token', { method: 'POST', body: JSON.stringify(data) }),
  getMe: () => request('/auth/me'),
  updateProfile: (data) => request('/auth/profile', { method: 'PUT', body: JSON.stringify(data) }),
  changePassword: (data) => request('/auth/change-password', { method: 'POST', body: JSON.stringify(data) }),
  getAllUsers: () => request('/auth/users'),
  getRoles: () => request('/auth/roles'),

  // Stations & Chargers
  getStations: (params = {}) => {
    const query = new URLSearchParams(params).toString();
    return request(`/stations${query ? `?${query}` : ''}`);
  },
  getStation: (id) => request(`/stations/${id}`),
  createStation: (data) => request('/stations', { method: 'POST', body: JSON.stringify(data) }),
  updateStation: (id, data) => request(`/stations/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteStation: (id) => request(`/stations/${id}`, { method: 'DELETE' }),

  getChargers: (params = {}) => {
    const query = new URLSearchParams(params).toString();
    return request(`/chargers${query ? `?${query}` : ''}`);
  },
  createCharger: (data) => request('/chargers', { method: 'POST', body: JSON.stringify(data) }),
  addConnector: (data) => request('/connectors', { method: 'POST', body: JSON.stringify(data) }),

  // Sessions & Billing
  getSessions: (params = {}) => {
    const query = new URLSearchParams(params).toString();
    return request(`/sessions${query ? `?${query}` : ''}`);
  },
  startSession: (data) => request('/sessions/start', { method: 'POST', body: JSON.stringify(data) }),
  stopSession: (data) => request('/sessions/stop', { method: 'POST', body: JSON.stringify(data) }),
  getTariffs: () => request('/tariffs'),
  createTariff: (data) => request('/tariffs', { method: 'POST', body: JSON.stringify(data) }),
  getInvoices: () => request('/invoices'),
  payInvoice: (data) => request('/payments', { method: 'POST', body: JSON.stringify(data) }),

  // Customers & Vehicles
  getCustomers: () => request('/customers'),
  getMyCustomerProfile: () => request('/customers/me'),
  getVehicles: () => request('/vehicles'),
  addVehicle: (data) => request('/vehicles', { method: 'POST', body: JSON.stringify(data) }),
  deleteVehicle: (id) => request(`/vehicles/${id}`, { method: 'DELETE' }),

  // Dashboard & Analytics
  getAnalyticsSummary: () => request('/analytics/summary'),
  getRevenueTrend: () => request('/analytics/revenue-trend'),
};
