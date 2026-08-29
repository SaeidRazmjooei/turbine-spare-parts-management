<script setup lang="ts">
withDefaults(
  defineProps<{
    title?: string;
    message?: string;
    icon?: string;
  }>(),
  {
    title: "No data found",
    message: "There are no records to display.",
    icon: "📋",
  },
);
</script>

<template>
  <div class="flex flex-col items-center justify-center py-16 text-center">
    <span class="mb-3 text-4xl opacity-50">{{ icon }}</span>
    <h3 class="mb-1 text-lg font-semibold text-[var(--color-foreground)]">{{ title }}</h3>
    <p class="max-w-sm text-sm text-[var(--color-muted)]">{{ message }}</p>
  </div>
</template>
