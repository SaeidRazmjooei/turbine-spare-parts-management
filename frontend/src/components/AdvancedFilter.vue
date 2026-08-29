<script setup lang="ts">
import { ref, computed } from "vue";
import type { FilterField, ActiveFilter } from "@/types/search";

const props = defineProps<{
  fields: FilterField[];
}>();

const emit = defineEmits<{
  (e: "update:filters", filters: ActiveFilter[]): void;
  (e: "clear"): void;
}>();

const filters = ref<ActiveFilter[]>([]);
const isExpanded = ref(false);

const operators: Record<string, Array<{ value: string; label: string }>> = {
  text: [
    { value: "icontains", label: "Contains" },
    { value: "exact", label: "Equals" },
    { value: "startswith", label: "Starts with" },
  ],
  select: [
    { value: "exact", label: "Equals" },
  ],
  number: [
    { value: "exact", label: "Equals" },
    { value: "gte", label: "≥" },
    { value: "lte", label: "≤" },
    { value: "gt", label: ">" },
    { value: "lt", label: "<" },
  ],
  date: [
    { value: "gte", label: "After" },
    { value: "lte", label: "Before" },
    { value: "exact", label: "On" },
  ],
  boolean: [
    { value: "exact", label: "Is" },
  ],
};

const activeFilterCount = computed(() => filters.value.filter((f) => f.value !== "").length);

function addFilter(): void {
  const unusedField = props.fields.find(
    (f) => !filters.value.some((af) => af.field === f.key)
  );
  filters.value.push({
    field: unusedField?.key ?? props.fields[0]?.key ?? "",
    operator: "icontains",
    value: "",
  });
  isExpanded.value = true;
}

function removeFilter(index: number): void {
  filters.value.splice(index, 1);
  emitFilters();
}

function clearAll(): void {
  filters.value = [];
  emit("clear");
  emitFilters();
}

function getFieldType(fieldKey: string): string {
  return props.fields.find((f) => f.key === fieldKey)?.type ?? "text";
}

function getFieldOptions(fieldKey: string) {
  return props.fields.find((f) => f.key === fieldKey)?.options ?? [];
}

function getDefaultOperator(fieldKey: string): string {
  const type = getFieldType(fieldKey);
  return operators[type]?.[0]?.value ?? "icontains";
}

function handleFieldChange(filter: ActiveFilter): void {
  filter.operator = getDefaultOperator(filter.field);
  emitFilters();
}

function emitFilters(): void {
  const validFilters = filters.value.filter((f) => f.field && f.value !== "");
  emit("update:filters", validFilters);
}
</script>

<template>
  <div class="space-y-2">
    <!-- Header row -->
    <div class="flex items-center justify-between">
      <button
        class="flex items-center gap-1.5 text-sm text-[var(--color-muted)] hover:text-[var(--color-foreground)] transition-colors"
        @click="isExpanded = !isExpanded"
      >
        <svg
          :class="['h-4 w-4 transition-transform', isExpanded ? 'rotate-90' : '']"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
        >
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
        </svg>
        Advanced Filters
        <span
          v-if="activeFilterCount > 0"
          class="rounded-full bg-primary-100 px-1.5 py-0.5 text-xs font-medium text-primary-700 dark:bg-primary-900/50 dark:text-primary-300"
        >
          {{ activeFilterCount }}
        </span>
      </button>
      <div class="flex gap-2">
        <button class="btn btn-ghost btn-xs" @click="addFilter">+ Add filter</button>
        <button
          v-if="activeFilterCount > 0"
          class="btn btn-ghost btn-xs text-danger-500"
          @click="clearAll"
        >
          Clear all
        </button>
      </div>
    </div>

    <!-- Filter rows -->
    <div v-if="isExpanded" class="space-y-2 rounded-lg border border-[var(--color-border)] bg-[var(--color-card)] p-3">
      <div v-if="filters.length === 0" class="py-4 text-center">
        <p class="text-sm text-[var(--color-muted)]">No filters applied</p>
        <button class="btn btn-primary btn-sm mt-2" @click="addFilter">Add your first filter</button>
      </div>

      <div
        v-for="(filter, index) in filters"
        :key="index"
        class="flex flex-wrap items-center gap-2"
      >
        <!-- Field selector -->
        <select
          v-model="filter.field"
          class="form-select w-40"
          @change="handleFieldChange(filter)"
        >
          <option v-for="field in fields" :key="field.key" :value="field.key">
            {{ field.label }}
          </option>
        </select>

        <!-- Operator selector -->
        <select v-model="filter.operator" class="form-select w-28">
          <option
            v-for="op in operators[getFieldType(filter.field)] ?? []"
            :key="op.value"
            :value="op.value"
          >
            {{ op.label }}
          </option>
        </select>

        <!-- Value input -->
        <template v-if="getFieldType(filter.field) === 'select'">
          <select
            v-model="filter.value"
            class="form-select w-44"
            @change="emitFilters"
          >
            <option value="">All</option>
            <option
              v-for="opt in getFieldOptions(filter.field)"
              :key="opt.value"
              :value="opt.value"
            >
              {{ opt.label }}
            </option>
          </select>
        </template>
        <template v-else-if="getFieldType(filter.field) === 'boolean'">
          <select v-model="filter.value" class="form-select w-28" @change="emitFilters">
            <option value="true">Yes</option>
            <option value="false">No</option>
          </select>
        </template>
        <template v-else-if="getFieldType(filter.field) === 'date'">
          <input
            v-model="filter.value"
            type="date"
            class="form-input w-44"
            @change="emitFilters"
          />
        </template>
        <template v-else-if="getFieldType(filter.field) === 'number'">
          <input
            v-model="filter.value"
            type="number"
            class="form-input w-28"
            placeholder="Value"
            @input="emitFilters"
          />
        </template>
        <template v-else>
          <input
            v-model="filter.value"
            type="text"
            class="form-input w-44"
            placeholder="Value"
            @input="emitFilters"
          />
        </template>

        <!-- Remove button -->
        <button
          class="rounded p-1 text-[var(--color-muted)] hover:bg-danger-50 hover:text-danger-500 transition-colors"
          title="Remove filter"
          @click="removeFilter(index)"
        >
          <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>
    </div>
  </div>
</template>
