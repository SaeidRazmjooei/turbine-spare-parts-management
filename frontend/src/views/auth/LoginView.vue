<script setup lang="ts">
import { ref } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const router = useRouter();
const route = useRoute();
const authStore = useAuthStore();

const username = ref("");
const password = ref("");
const showPassword = ref(false);

async function handleLogin(): Promise<void> {
  try {
    await authStore.login({ username: username.value, password: password.value });
    const redirect = (route.query.redirect as string) || "/dashboard";
    router.push(redirect);
  } catch {
    // Error is handled by the store
  }
}
</script>

<template>
  <div class="flex min-h-screen items-center justify-center bg-gray-50 px-4">
    <div class="w-full max-w-md space-y-8">
      <div class="text-center">
        <h1 class="text-3xl font-bold tracking-tight text-gray-900">
          Turbine Spare Parts
        </h1>
        <p class="mt-2 text-sm text-gray-600">
          Inventory Management System
        </p>
      </div>

      <form class="card space-y-6" @submit.prevent="handleLogin">
        <div>
          <label for="username" class="label">Username</label>
          <input
            id="username"
            v-model="username"
            type="text"
            class="input mt-1"
            placeholder="Enter your username"
            required
            autocomplete="username"
          />
        </div>

        <div>
          <label for="password" class="label">Password</label>
          <input
            id="password"
            v-model="password"
            :type="showPassword ? 'text' : 'password'"
            class="input mt-1"
            placeholder="Enter your password"
            required
            autocomplete="current-password"
          />
        </div>

        <div v-if="authStore.error" class="rounded-md bg-danger-50 p-3 text-sm text-danger-600">
          {{ authStore.error }}
        </div>

        <button
          type="submit"
          class="btn-primary w-full"
          :disabled="authStore.loading"
        >
          <span v-if="authStore.loading">Signing in…</span>
          <span v-else>Sign in</span>
        </button>
      </form>
    </div>
  </div>
</template>
