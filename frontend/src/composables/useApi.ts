/**
 * useApi composable – standardized async data fetching with loading/error states.
 */
import { ref } from "vue";

import type { LoadingState } from "@/types";

export function useApi<T>() {
  const data = ref<T | null>(null) as { value: T | null };
  const state = ref<LoadingState>("idle");
  const error = ref<string | null>(null);

  async function execute(promise: Promise<{ data: T }>): Promise<T | null> {
    state.value = "loading";
    error.value = null;
    try {
      const response = await promise;
      data.value = response.data;
      state.value = "success";
      return response.data;
    } catch (err: any) {
      state.value = "error";
      error.value = err.response?.data?.detail ?? err.message ?? "An error occurred";
      return null;
    }
  }

  function reset(): void {
    data.value = null;
    state.value = "idle";
    error.value = null;
  }

  return { data, state, error, execute, reset };
}
