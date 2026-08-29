<script setup lang="ts">
import { computed } from "vue";

const props = withDefaults(
  defineProps<{
    totalItems: number;
    currentPage: number;
    perPage?: number;
  }>(),
  {
    perPage: 25,
  },
);

const emit = defineEmits<{
  "update:currentPage": [page: number];
}>();

const totalPages = computed(() => Math.max(1, Math.ceil(props.totalItems / props.perPage)));

const startItem = computed(() =>
  props.totalItems === 0 ? 0 : (props.currentPage - 1) * props.perPage + 1,
);
const endItem = computed(() =>
  Math.min(props.currentPage * props.perPage, props.totalItems),
);

const visiblePages = computed(() => {
  const total = totalPages.value;
  const current = props.currentPage;
  const delta = 2;
  const pages: (number | "...")[] = [];

  const rangeStart = Math.max(2, current - delta);
  const rangeEnd = Math.min(total - 1, current + delta);

  pages.push(1);
  if (rangeStart > 2) pages.push("...");
  for (let i = rangeStart; i <= rangeEnd; i++) pages.push(i);
  if (rangeEnd < total - 1) pages.push("...");
  if (total > 1) pages.push(total);

  return pages;
});

function goToPage(page: number) {
  if (page >= 1 && page <= totalPages.value) {
    emit("update:currentPage", page);
  }
}
</script>

<template>
  <div v-if="totalItems > 0" class="flex items-center justify-between">
    <p class="text-sm text-[var(--color-muted)]">
      Showing <span class="font-medium text-[var(--color-foreground)]">{{ startItem }}</span>
      to <span class="font-medium text-[var(--color-foreground)]">{{ endItem }}</span>
      of <span class="font-medium text-[var(--color-foreground)]">{{ totalItems }}</span> results
    </p>
    <div class="flex items-center gap-1">
      <button
        class="btn-icon btn-ghost text-xs"
        :disabled="currentPage === 1"
        @click="goToPage(currentPage - 1)"
      >
        ‹
      </button>
      <template v-for="page in visiblePages" :key="String(page)">
        <span v-if="page === '...'" class="px-1 text-[var(--color-muted)]">…</span>
        <button
          v-else
          :class="[
            'btn-icon btn-ghost text-xs',
            page === currentPage ? 'bg-primary-100 text-primary-700 dark:bg-primary-900/50 dark:text-primary-300' : '',
          ]"
          @click="goToPage(page as number)"
        >
          {{ page }}
        </button>
      </template>
      <button
        class="btn-icon btn-ghost text-xs"
        :disabled="currentPage === totalPages"
        @click="goToPage(currentPage + 1)"
      >
        ›
      </button>
    </div>
  </div>
</template>
