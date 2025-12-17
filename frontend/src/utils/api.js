import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor - Token ekle
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    // 401 Unauthorized durumunda token'ı temizle ve login'e yönlendir
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

// API Functions
export const ordersAPI = {
  getAll: (params) => api.get('/orders', { params }),
  getById: (id) => api.get(`/orders/${id}`),
  upload: (formData) => api.post('/orders/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  delete: (id) => api.delete(`/orders/${id}`),
  bulkDelete: (orderIds) => api.post('/orders/bulk-delete', { order_ids: orderIds }),
  deleteAll: () => api.delete('/orders/all'),
  debugStats: () => api.get('/orders/debug/stats'),
}

export const productsAPI = {
  getAll: (params) => api.get('/products', { params }),
  getById: (id) => api.get(`/products/${id}`),
  search: (query) => api.get(`/products/search?q=${query}`),
  getCount: (search) => api.get('/products/count', { params: { search } }),
  upload: (formData) => api.post('/products/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  deleteAll: () => api.delete('/products/all'),
}

export const optimizationAPI = {
  create: (data) => api.post('/optimization/create', data),
  getSession: (id) => api.get(`/optimization/session/${id}`),
  getStatus: (id) => api.get(`/optimization/status/${id}`),
}

export const cuttingPlansAPI = {
  getAll: (sessionId) => {
    const params = sessionId ? { session_id: sessionId } : {}
    return api.get('/cutting-plans', { params })
  },
  getById: (id) => api.get(`/cutting-plans/${id}`),
}

export const reportsAPI = {
  getBySession: (sessionId) => api.get(`/reports/session/${sessionId}`),
  getSummary: () => api.get('/reports/summary'),
}

export const dashboardAPI = {
  getStats: () => api.get('/dashboard/stats'),
}

export const stockAPI = {
  getAll: (params) => api.get('/stock', { params }),
  getAllIds: (params) => api.get('/stock/all-ids', { params }),
  getById: (id) => api.get(`/stock/${id}`),
  getCount: (params) => api.get('/stock/count', { params }),
  create: (data) => api.post('/stock', data),
  update: (id, data) => api.put(`/stock/${id}`, data),
  delete: (id) => api.delete(`/stock/${id}`),
  bulkDelete: (stockIds) => api.post('/stock/bulk-delete', { stock_ids: stockIds }),
  deleteAll: () => api.delete('/stock/all'),
  upload: (formData) => api.post('/stock/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
}

export const authAPI = {
  googleLogin: (data) => api.post('/auth/google', data),
  getMe: () => api.get('/auth/me'),
  logout: () => api.post('/auth/logout'),
}

export const uploadHistoryAPI = {
  getAll: (params) => api.get('/upload-history', { params }),
  getCount: (params) => api.get('/upload-history/count', { params }),
  delete: (uploadId) => api.delete(`/upload-history/${uploadId}`),
}

export default api
