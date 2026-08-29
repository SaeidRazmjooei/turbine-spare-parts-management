<script setup lang="ts">
/**
 * DataTable – data table with sortable columns.
 *
 * Usage:
 *   <DataTable :columns="columns" :rows="data" :loading="isLoading" />
 */
import { ref, computed } from "vue";

export interface Column {
  key: string;
  label: string;
  sortable?: boolean;
  align?: "left" | "center" | "right";
  width?: string;
  class?: string;
  slot?: string;
}

const props = withDefaults(
  defineProps<{
    columns: Column[];
    rows: Record<string, any>[];
    loading?: boolean;
    emptyMessage?: string;
    rowKey?: string;
    striped?: boolean;
    hoverable?: boolean;
    compact?: boolean;
  }>(),
  {
    loading: false,
    emptyMessage: "No data found",
    rowKey: "id",
    striped: true,
    hoverable: true,
    compact: false,
  },
);

const emit = defineEmits<{
  rowClick: [row: Record<string, any>];
  sort: [field: string, direction: "asc" | "desc"];
}>();

const sortField = ref<string>("");
const sortDirection = ref<"asc" | "desc">("asc");

function toggleSort(col: Column) {
  if (!col.sortable) return;
  if (sortField.value === col.key) {
    sortDirection.value = sortDirection.value === "asc" ? "desc" : "asc";
  } else {
    sortField.value = col.key;
    sortDirection.value = "asc";
  }
  emit("sort", sortField.value, sortDirection.value);
}

const sortedRows = computed(() => {
  if (!sortField.value) return props.rows;
  const field = sortField.value;
  const dir = sortDirection.value === "asc" ? 1 : -1;
  return [...props.rows].sort((a, b) => {
    const aVal = a[field];
    const bVal = b[field];
    if (aVal == null) return 1;
    if (bVal == null) return -1;
    if (typeof aVal === "string") return aVal.localeCompare(bVal) * dir;
    return (aVal - bVal) * dir;
  });
});

function alignClass(align?: string) {
  if (align === "center") return "text-center";
  if (align === "right") return "text-right";
  return "text-left";
}
</script>

<template>
  <div class="overflow-x-auto">
    <table class="data-table">
      <thead>
        <tr>
          <th
            v-for="col in columns"
            :key="col.key"
            :class="[
              alignClass(col.align),
              col.sortable ? 'cursor-pointer select-none hover:text-[var(--color-foreground)]' : '',
              col.width ? `w-[${col.width}]` : '',
              col.class,
            ]"
            @click="toggleSort(col)"
          >
            <span class="flex items-center gap-1">
              {{ col.label }}
              <span v-if="col.sortable && sortField === col.key" class="text-primary-500">
                {{ sortDirection === "asc" ? "▲" : "▼" }}
              </span>
            </span>
          </th>
        </tr>
      </thead>
      <tbody v-if="!loading && rows.length > 0">
        <tr
          v-for="(row, idx) in sortedRows"
          :key="(row as any)[rowKey] ?? idx"
          class="cursor-pointer"
          @click="emit('rowClick', row)"
        >
          <td
            v-for="col in columns"
            :key="col.key"
            :class="[alignClass(col.align), col.class]"
          >
            <slot :name="col.slot ?? col.key" :row="row" :value="row[col.key]">
              {{ row[col.key] ?? "—" }}
            </slot>
          </td>
        </tr>
      </tbody>
    </table>

    <!-- Loading -->
    <div v-if="loading" class="flex items-center justify-center py-12">
      <svg class="h-6 w-6 animate-spin text-primary-500" viewBox="0 0 24 24" fill="none">
        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" />
        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
      </svg>
    </div>

    <!-- Empty -->
    <div v-else-if="rows.length === 0" class="py-12 text-center">
      <p class="text-sm text-[var(--color-muted)]">{{ emptyMessage }}</p>
    </div>
  </div>
</template>
