/**
 * Global search API service.
 */
import apiClient from "./api";
import type { GlobalSearchResponse } from "@/types/search";

export const searchApi = {
  global(query: string, limit: number = 5) {
    return apiClient.get<GlobalSearchResponse>("/search/", {
      params: { q: query, limit },
    });
  },
};
