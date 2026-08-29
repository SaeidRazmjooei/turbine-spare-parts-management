/**
 * Notifications & Audit Logs API service.
 */
import apiClient from "./api";

// ---------------------------------------------------------------------------
// Notifications
// ---------------------------------------------------------------------------

export const notificationsApi = {
  list(params?: Record<string, unknown>) {
    return apiClient.get("/notifications/", { params });
  },

  unreadCount() {
    return apiClient.get<{ count: number }>("/notifications/unread-count/");
  },

  markRead(id: string) {
    return apiClient.post(`/notifications/${id}/mark-read/`);
  },

  markAllRead() {
    return apiClient.post("/notifications/mark-all-read/");
  },

  get(id: string) {
    return apiClient.get(`/notifications/${id}/`);
  },

  delete(id: string) {
    return apiClient.delete(`/notifications/${id}/`);
  },
};

// ---------------------------------------------------------------------------
// Audit Logs
// ---------------------------------------------------------------------------

export const auditLogsApi = {
  list(params?: Record<string, unknown>) {
    return apiClient.get("/audit-logs/", { params });
  },

  get(id: string) {
    return apiClient.get(`/audit-logs/${id}/`);
  },
};
