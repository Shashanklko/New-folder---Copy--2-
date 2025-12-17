import api from "./client";

// BACKEND: Hospital endpoints
export const HospitalAPI = {
  list: (params = {}) => api.get("/hospital", { params }).then((r) => r.data?.data || []).catch(() => []),
  get: (id) => api.get(`/hospital/${id}`).then((r) => r.data?.data || null).catch(() => null),
  create: (payload) => api.post("/hospital", payload).then((r) => r.data?.data || null).catch(() => null),
};

// BACKEND: Pharma endpoints
export const PharmaAPI = {
  list: (params = {}) => api.get("/pharma", { params }).then((r) => r.data?.data || []).catch(() => []),
  get: (id) => api.get(`/pharma/${id}`).then((r) => r.data?.data || null).catch(() => null),
  create: (payload) => api.post("/pharma", payload).then((r) => r.data?.data || null).catch(() => null),
};

// BACKEND: Social endpoints
export const SocialAPI = {
  list: (params = {}) => api.get("/social", { params }).then((r) => r.data?.data || []).catch(() => []),
  get: (id) => api.get(`/social/${id}`).then((r) => r.data?.data || null).catch(() => null),
  create: (payload) => api.post("/social", payload).then((r) => r.data?.data || null).catch(() => null),
};

// BACKEND: Summary endpoints
export const SummaryAPI = {
  list: (params = {}) => api.get("/summary", { params }).then((r) => r.data?.data || []).catch(() => []),
  getLatest: () => api.get("/summary/latest").then((r) => r.data?.data || []).catch(() => []),
  getDistrictTrend: (district) => api.get(`/summary/district/${district}`).then((r) => r.data?.data || []).catch(() => []),
};

// BACKEND: Alerts endpoints
export const AlertsAPI = {
  list: (params = {}) => api.get("/alerts", { params }).then((r) => r.data?.data || []).catch(() => []),
};

// BACKEND: Auth endpoints
export const AuthAPI = {
  login: (username, password) => api.post("/auth/login", { username, password }).then((r) => r.data),
  register: (username, email, password) => api.post("/auth/register", { username, email, password }).then((r) => r.data),
  logout: () => api.post("/auth/logout").then((r) => r.data),
};

// BACKEND: Data endpoints
export const DataAPI = {
  fetchCovidData: (days = 30) => api.post(`/data/fetch-covid?days=${days}`).then((r) => r.data?.data || null).catch(() => null),
  generateReport: () => api.get("/data/report").then((r) => r.data?.data || null).catch(() => null),
};


