<script setup lang="ts">
import { ref, watch } from "vue";

const props = withDefaults(
  defineProps<{
    modelValue?: string;
    placeholder?: string;
    debounce?: number;
  }>(),
  {
    modelValue: "",
    placeholder: "Search…",
    debounce: 300,
  },
);

const emit = defineEmits<{
  "update:modelValue": [value: string];
  search: [value: string];
}>();

const localValue = ref(props.modelValue);
let timer: ReturnType<typeof setTimeout>;

watch(
  () => props.modelValue,
  (val) => {
    localValue.value = val;
  },
);

function onInput(e: Event) {
  const val = (e.target as HTMLInputElement).value;
  localValue.value = val;
  clearTimeout(timer);
  timer = setTimeout(() => {
    emit("update:modelValue", val);
    emit("search", val);
  }, props.debounce);
}

function clear() {
  localValue.value = "";
  emit("update:modelValue", "");
  emit("search", "");
}
</script>

<template>
  <div class="relative">
    <div class="pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3">
      <svg class="h-4 w-4 text-[var(--color-muted)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
      </svg>
    </div>
    <input
      :value="localValue"
      type="text"
      :placeholder="placeholder"
      class="input pl-10 pr-9"
      @input="onInput"
    />
    <button
      v-if="localValue"
      class="absolute inset-y-0 right-0 flex items-center pr-3 text-[var(--color-muted)] hover:text-[var(--color-foreground)]"
      @click="clear"
    >
      <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
      </svg>
    </button>
  </div>
</template>
