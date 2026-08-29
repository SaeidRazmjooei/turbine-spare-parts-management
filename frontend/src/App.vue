<script setup lang="ts">
import { computed, onMounted } from "vue";
import { RouterView, useRoute } from "vue-router";
import DefaultLayout from "@/layouts/DefaultLayout.vue";
import { useAuthStore } from "@/stores/auth";

const route = useRoute();
const authStore = useAuthStore();

const layout = computed(() => {
  return route.meta.layout === "blank" ? null : DefaultLayout;
});

// Fetch profile if token exists but user is not loaded
onMounted(async () => {
  if (authStore.accessToken && !authStore.user) {
    try {
      await authStore.fetchProfile();
    } catch {
      // Profile fetch failed; tokens will be cleared
    }
  }
});
</script>

<template>
  <template v-if="layout">
    <component :is="layout">
      <RouterView />
    </component>
  </template>
  <RouterView v-else />
</template>

<style>
/* Global app styles are imported via main.ts → assets/main.css */
</style>
