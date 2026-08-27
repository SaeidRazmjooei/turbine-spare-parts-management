/**
 * API service layer.
 *
 * Centralizes all HTTP communication with the Django backend.
 * Handles JWT token injection, refresh, and error normalization.
 */
import axios, { type AxiosInstance, type AxiosResponse } from "axios";

import type { ApiResponse, LoginCredentials, User } from "@/types";

// ---------------------------------------------------------------------------
// Axios instance
// ---------------------------------------------------------------------------

const apiClient: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "/api/v1",
  timeout: 30_000,
  headers: {
    "Content-Type": "application/json",
  },
});

// ---------------------------------------------------------------------------
// Request interceptor – attach JWT access token
// ---------------------------------------------------------------------------

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ---------------------------------------------------------------------------
// Response interceptor – refresh on 401
// ---------------------------------------------------------------------------

let isRefreshing = false;
let failedQueue: Array<{
  resolve: (token: string) => void;
  reject: (error: Error) => void;
}> = [];

function processQueue(error: Error | null, token: string | null): void {
  failedQueue.forEach((promise) => {
    if (error) {
      promise.reject(error);
    } else if (token) {
      promise.resolve(token);
    }
  });
  failedQueue = [];
}

apiClient.interceptors.response.use(
  (response: AxiosResponse) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise<string>((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        }).then((token) => {
          originalRequest.headers.Authorization = `Bearer ${token}`;
          return apiClient(originalRequest);
        });
      }

      originalRequest._retry = true;
      isRefreshing = true;

      const refreshToken = localStorage.getItem("refresh_token");
      if (!refreshToken) {
        localStorage.removeItem("access_token");
        window.location.href = "/login";
        return Promise.reject(error);
      }

      try {
        const { data } = await axios.post("/api/v1/accounts/token/refresh/", {
          refresh: refreshToken,
        });
        localStorage.setItem("access_token", data.access);
        if (data.refresh) {
          localStorage.setItem("refresh_token", data.refresh);
        }
        processQueue(null, data.access);
        originalRequest.headers.Authorization = `Bearer ${data.access}`;
        return apiClient(originalRequest);
      } catch (refreshError) {
        processQueue(refreshError as Error, null);
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        window.location.href = "/login";
        return Promise.reject(refreshError);
      } finally {
        isRefreshing = false;
      }
    }

    return Promise.reject(error);
  }
);

// ---------------------------------------------------------------------------
// API modules
// ---------------------------------------------------------------------------

export const authApi = {
  login(credentials: LoginCredentials) {
    return apiClient.post<ApiResponse<{ access: string; refresh: string; user: User }>>(
      "/accounts/login/",
      credentials,
    );
  },
  logout(refreshToken: string) {
    return apiClient.post("/accounts/logout/", { refresh: refreshToken });
  },
  profile() {
    return apiClient.get<ApiResponse<User>>("/accounts/profile/");
  },
  refresh(refreshToken: string) {
    return axios.post<{ access: string; refresh: string }>("/api/v1/accounts/token/refresh/", {
      refresh: refreshToken,
    });
  },
};

export const usersApi = {
  list(params?: Record<string, unknown>) {
    return apiClient.get("/accounts/users/", { params });
  },
  get(id: string) {
    return apiClient.get(`/accounts/users/${id}/`);
  },
  create(data: Record<string, unknown>) {
    return apiClient.post("/accounts/users/", data);
  },
  update(id: string, data: Record<string, unknown>) {
    return apiClient.patch(`/accounts/users/${id}/`, data);
  },
  delete(id: string) {
    return apiClient.delete(`/accounts/users/${id}/`);
  },
};

export const turbinesApi = {
  list(params?: Record<string, unknown>) {
    return apiClient.get("/turbines/", { params });
  },
  get(id: string) {
    return apiClient.get(`/turbines/${id}/`);
  },
};

export const equipmentApi = {
  list(params?: Record<string, unknown>) {
    return apiClient.get("/equipment/", { params });
  },
  get(id: string) {
    return apiClient.get(`/equipment/${id}/`);
  },
};

export const sparePartsApi = {
  list(params?: Record<string, unknown>) {
    return apiClient.get("/spare-parts/", { params });
  },
  get(id: string) {
    return apiClient.get(`/spare-parts/${id}/`);
  },
};

export const inventoryApi = {
  list(params?: Record<string, unknown>) {
    return apiClient.get("/inventory/", { params });
  },
  get(id: string) {
    return apiClient.get(`/inventory/${id}/`);
  },
};

export const warehousesApi = {
  list(params?: Record<string, unknown>) {
    return apiClient.get("/warehouses/", { params });
  },
  get(id: string) {
    return apiClient.get(`/warehouses/${id}/`);
  },
};

export const procurementApi = {
  list(params?: Record<string, unknown>) {
    return apiClient.get("/procurement/", { params });
  },
  get(id: string) {
    return apiClient.get(`/procurement/${id}/`);
  },
};

export const suppliersApi = {
  list(params?: Record<string, unknown>) {
    return apiClient.get("/suppliers/", { params });
  },
  get(id: string) {
    return apiClient.get(`/suppliers/${id}/`);
  },
};

export default apiClient;
