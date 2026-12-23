import axios from "axios";

const api = axios.create({ baseURL: "http://127.0.0.1:8000" });
const PUBLIC = ["/login/", "/register/", "/token/refresh/"];
const KEYS = ["access", "refresh", "role", "name"];

export const HOME = {
  PLATFORM_OWNER: "/platform",
  HOTEL_ADMIN: "/hotel-admin",
  RECEPTIONIST: "/reception",
  HOUSEKEEPING: "/housekeeping",
  GUEST: "/",
};

export const read = (key) =>
  localStorage.getItem(key) ?? sessionStorage.getItem(key);

export function clearSession() {
  KEYS.forEach((key) => {
    localStorage.removeItem(key);
    sessionStorage.removeItem(key);
  });
}

export function saveSession({ user, tokens }, remember) {
  clearSession();
  const store = remember ? localStorage : sessionStorage;
  store.setItem("access", tokens.access_token);
  store.setItem("refresh", tokens.refresh_token);
  store.setItem("role", user.role);
  store.setItem("name", user.full_name);
}

export function errorMessage(err) {
  if (!err.response) return "Cannot reach the server. Is Django running?";
  if (err.response.status !== 400) return "Something went wrong. Please try again.";
  return Object.values(err.response.data).flat().join(" ");
}

api.interceptors.request.use((config) => {
  const token = read("access");
  if (token && !PUBLIC.includes(config.url)) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// When the access token expires, get a new one and repeat the request once.
api.interceptors.response.use((response) => response, async (err) => {
  const request = err.config;
  if (err.response?.status !== 401 || request.retried || PUBLIC.includes(request.url)) {
    throw err;
  }
  request.retried = true;
  try {
    const { data } = await api.post("/token/refresh/", { refresh: read("refresh") });
    const store = localStorage.getItem("refresh") ? localStorage : sessionStorage;
    store.setItem("access", data.access);
  } catch (refreshError) {
    clearSession();
    window.location.assign("/login");
    throw refreshError;
  }
  return api(request);
});

export default api;