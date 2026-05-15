import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  withCredentials: true, // Crucial for HttpOnly cookies
});

// Interceptor to fetch and attach CSRF token automatically
api.interceptors.request.use(async (config) => {
  // Methods that require CSRF protection
  if (['post', 'put', 'patch', 'delete'].includes(config.method)) {
    // Basic attempt to read from standard cookie if available
    let csrfToken = document.cookie.split('; ').find(row => row.startsWith('csrftoken='))?.split('=')[1];
    
    // If not found (or even if found, as best practice), ensure we have the token
    if (!csrfToken && config.url !== '/auth/csrf/') {
      try {
        const response = await axios.get('http://localhost:8000/api/auth/csrf/', { withCredentials: true });
        csrfToken = response.data.csrfToken;
      } catch (error) {
        console.error("Failed to fetch CSRF token");
      }
    }

    if (csrfToken) {
      config.headers['X-CSRFToken'] = csrfToken;
    }
  }
  return config;
}, (error) => {
  return Promise.reject(error);
});

export default api;
