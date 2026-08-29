<script setup lang="ts">
withDefaults(
  defineProps<{
    title?: string;
    message?: string;
    onRetry?: () => void;
  }>(),
  {
    title: "Something went wrong",
    message: "An unexpected error occurred. Please try again.",
  },
);
</script>

<template>
  <div class="flex flex-col items-center justify-center py-16 text-center">
    <div class="mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-red-100 dark:bg-red-900/30">
      <span class="text-2xl">⚠️</span>
    </div>
    <h3 class="mb-1 text-lg font-semibold text-[var(--color-foreground)]">{{ title }}</h3>
    <p class="mb-4 max-w-sm text-sm text-[var(--color-muted)]">{{ message }}</p>
    <button v-if="onRetry" class="btn-primary" @click="onRetry">Try Again</button>
  </div>
</template>
