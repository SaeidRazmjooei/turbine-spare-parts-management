<script setup lang="ts">
withDefaults(
  defineProps<{
    message?: string;
    fullScreen?: boolean;
  }>(),
  {
    message: "Loading…",
    fullScreen: false,
  },
);
</script>

<template>
  <div
    :class="[
      'flex flex-col items-center justify-center gap-3',
      fullScreen ? 'h-full min-h-[400px]' : 'py-12',
    ]"
  >
    <svg class="h-8 w-8 animate-spin text-primary-500" viewBox="0 0 24 24" fill="none">
      <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" />
      <path
        class="opacity-75"
        fill="currentColor"
        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
      />
    </svg>
    <p class="text-sm text-[var(--color-muted)]">{{ message }}</p>
  </div>
</template>
