/**
 * Dashboard API service.
 */
import apiClient from "@/services/api";
import type { DashboardData } from "@/types/dashboard";

export const dashboardApi = {
  get(): Promise<DashboardData> {
    return apiClient.get("/reports/dashboard/").then((r) => r.data);
  },
};
