<script setup lang="ts">
export interface BreadcrumbItem {
  label: string;
  to?: string;
  icon?: string;
}

defineProps<{
  items: BreadcrumbItem[];
}>();
</script>

<template>
  <nav class="flex items-center gap-1.5 text-sm" aria-label="Breadcrumb">
    <template v-for="(item, idx) in items" :key="idx">
      <span v-if="idx > 0" class="text-[var(--color-muted)]">/</span>
      <router-link
        v-if="item.to && idx < items.length - 1"
        :to="item.to"
        class="flex items-center gap-1 text-[var(--color-muted)] hover:text-primary-600 transition-colors"
      >
        <span v-if="item.icon" class="text-xs">{{ item.icon }}</span>
        {{ item.label }}
      </router-link>
      <span v-else class="flex items-center gap-1 font-medium text-[var(--color-foreground)]">
        <span v-if="item.icon" class="text-xs">{{ item.icon }}</span>
        {{ item.label }}
      </span>
    </template>
  </nav>
</template>
