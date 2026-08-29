<script setup lang="ts">
import type { FilterConfig } from "@/types";

const props = defineProps<{
  filters: FilterConfig[];
  modelValue: Record<string, unknown>;
}>();

const emit = defineEmits<{
  "update:modelValue": [filters: Record<string, unknown>];
  apply: [];
  reset: [];
}>();

function updateFilter(key: string, value: unknown) {
  emit("update:modelValue", { ...props.modelValue, [key]: value ?? undefined });
}

function handleApply() {
  emit("apply");
}

function handleReset() {
  const reset: Record<string, unknown> = {};
  props.filters.forEach((f) => {
    reset[f.key] = undefined;
  });
  emit("update:modelValue", reset);
  emit("reset");
}
</script>

<template>
  <div class="flex flex-wrap items-end gap-4">
    <div
      v-for="filter in filters"
      :key="filter.key"
      class="form-group"
    >
      <label :for="`filter-${filter.key}`" class="label">{{ filter.label }}</label>
      <input
        v-if="filter.type === 'text'"
        :id="`filter-${filter.key}`"
        type="text"
        class="input"
        :placeholder="filter.placeholder"
        :value="modelValue[filter.key]"
        @input="updateFilter(filter.key, ($event.target as HTMLInputElement).value)"
      />
      <select
        v-else-if="filter.type === 'select'"
        :id="`filter-${filter.key}`"
        class="select"
        :value="modelValue[filter.key]"
        @change="updateFilter(filter.key, ($event.target as HTMLSelectElement).value || undefined)"
      >
        <option value="">All</option>
        <option v-for="opt in filter.options" :key="opt.value" :value="opt.value" :disabled="opt.disabled">
          {{ opt.label }}
        </option>
      </select>
      <input
        v-else-if="filter.type === 'date'"
        :id="`filter-${filter.key}`"
        type="date"
        class="input"
        :value="modelValue[filter.key]"
        @input="updateFilter(filter.key, ($event.target as HTMLInputElement).value || undefined)"
      />
      <label
        v-else-if="filter.type === 'boolean'"
        :for="`filter-${filter.key}`"
        class="flex items-center gap-2"
      >
        <input
          :id="`filter-${filter.key}`"
          type="checkbox"
          class="h-4 w-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
          :checked="!!modelValue[filter.key]"
          @change="updateFilter(filter.key, ($event.target as HTMLInputElement).checked || undefined)"
        />
        <span class="text-sm text-[var(--color-muted)]">{{ filter.placeholder ?? filter.label }}</span>
      </label>
    </div>
    <div class="flex gap-2">
      <button class="btn-primary btn-sm" @click="handleApply">Apply</button>
      <button class="btn-secondary btn-sm" @click="handleReset">Reset</button>
    </div>
  </div>
</template>
