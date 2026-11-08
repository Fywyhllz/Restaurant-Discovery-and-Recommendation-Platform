import http from './http.js'

export const authApi = {
  register: (data) => http.post('/auth/register', data),
  login: (data) => http.post('/auth/login', data),
  me: () => http.get('/auth/me'),
}

export const restaurantApi = {
  list: (params) => http.get('/restaurants', { params }),
  detail: (id) => http.get(`/restaurants/${id}`),
  recommendations: (params) => http.get('/recommendations', { params }),
  cuisines: () => http.get('/cuisines'),
  districts: () => http.get('/districts'),
  favorites: () => http.get('/favorites'),
  addFavorite: (id) => http.post(`/favorites/${id}`),
  removeFavorite: (id) => http.delete(`/favorites/${id}`),
  review: (id, data) => http.post(`/restaurants/${id}/reviews`, data),
  getPreferences: () => http.get('/preferences'),
  setPreferences: (cuisine_ids) => http.put('/preferences', { cuisine_ids }),
}
