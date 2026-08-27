/**
 * Authentication store.
 *
 * Manages JWT tokens, current user state, login/logout flows, and token refresh.
 */
import { defineStore } from "pinia";
import { ref, computed } from "vue";

import { authApi } from "@/services/api";
import type { AuthTokens, LoginCredentials, User } from "@/types";

export const useAuthStore = defineStore("auth", () => {
  // ---------------------------------------------------------------------------
  // State
  // ---------------------------------------------------------------------------

  const user = ref<User | null>(null);
  const accessToken = ref<string | null>(localStorage.getItem("access_token"));
  const refreshToken = ref<string | null>(localStorage.getItem("refresh_token"));
  const loading = ref(false);
  const error = ref<string | null>(null);

  // ---------------------------------------------------------------------------
  // Getters
  // ---------------------------------------------------------------------------

  const isAuthenticated = computed(() => !!accessToken.value && !!user.value);
  const isAdmin = computed(() => user.value?.is_staff ?? false);
  const fullName = computed(() => user.value?.full_name ?? "");

  // ---------------------------------------------------------------------------
  // Actions
  // ---------------------------------------------------------------------------

  async function login(credentials: LoginCredentials): Promise<void> {
    loading.value = true;
    error.value = null;
    try {
      const response = await authApi.login(credentials);
      const result = response.data.data;
      if (!result) throw new Error("No data in response");
      setTokens(result);
      user.value = result.user;
    } catch (err: any) {
      error.value = err.response?.data?.detail ?? "Login failed";
      throw err;
    } finally {
      loading.value = false;
    }
  }

  async function logout(): Promise<void> {
    try {
      if (refreshToken.value) {
        await authApi.logout(refreshToken.value);
      }
    } catch {
      // Logout endpoint failure is non-critical
    } finally {
      clearTokens();
      user.value = null;
    }
  }

  async function fetchProfile(): Promise<void> {
    if (!accessToken.value) return;
    try {
      const response = await authApi.profile();
      user.value = response.data.data ?? null;
    } catch {
      clearTokens();
    }
  }

  async function refreshAccessToken(): Promise<void> {
    if (!refreshToken.value) throw new Error("No refresh token");
    try {
      const response = await authApi.refresh(refreshToken.value);
      accessToken.value = response.data.access;
      refreshToken.value = response.data.refresh;
      localStorage.setItem("access_token", response.data.access);
      localStorage.setItem("refresh_token", response.data.refresh);
    } catch {
      clearTokens();
      throw new Error("Token refresh failed");
    }
  }

  // ---------------------------------------------------------------------------
  // Helpers
  // ---------------------------------------------------------------------------

  function setTokens(data: AuthTokens): void {
    accessToken.value = data.access;
    refreshToken.value = data.refresh;
    localStorage.setItem("access_token", data.access);
    localStorage.setItem("refresh_token", data.refresh);
  }

  function clearTokens(): void {
    accessToken.value = null;
    refreshToken.value = null;
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
  }

  return {
    // State
    user,
    accessToken,
    refreshToken,
    loading,
    error,
    // Getters
    isAuthenticated,
    isAdmin,
    fullName,
    // Actions
    login,
    logout,
    fetchProfile,
    refreshAccessToken,
  };
});
