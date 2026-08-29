<script setup lang="ts">
import { computed } from "vue";

const props = withDefaults(
  defineProps<{
    label: string;
    value: string | number;
    icon?: string;
    trend?: "up" | "down" | "neutral";
    trendValue?: string;
    color?: "primary" | "success" | "warning" | "danger" | "info";
  }>(),
  {
    icon: "📊",
    trend: "neutral",
    color: "primary",
  },
);

const colorClasses = computed(() => {
  const map: Record<string, string> = {
    primary: "bg-primary-50 text-primary-600 dark:bg-primary-900/30 dark:text-primary-400",
    success: "bg-emerald-50 text-emerald-600 dark:bg-emerald-900/30 dark:text-emerald-400",
    warning: "bg-amber-50 text-amber-600 dark:bg-amber-900/30 dark:text-amber-400",
    danger: "bg-red-50 text-red-600 dark:bg-red-900/30 dark:text-red-400",
    info: "bg-blue-50 text-blue-600 dark:bg-blue-900/30 dark:text-blue-400",
  };
  return map[props.color] ?? map.primary;
});

const trendIcon = computed(() => {
  if (props.trend === "up") return "↑";
  if (props.trend === "down") return "↓";
  return "→";
});

const trendClass = computed(() => {
  if (props.trend === "up") return "text-emerald-600 dark:text-emerald-400";
  if (props.trend === "down") return "text-red-600 dark:text-red-400";
  return "text-[var(--color-muted)]";
});
</script>

<template>
  <div class="kpi-card group">
    <div class="flex items-start justify-between">
      <div>
        <p class="kpi-label">{{ label }}</p>
        <p class="kpi-value mt-1">{{ value }}</p>
      </div>
      <div :class="['flex h-10 w-10 items-center justify-center rounded-lg', colorClasses]">
        <span class="text-lg">{{ icon }}</span>
      </div>
    </div>
    <div v-if="trendValue" :class="['mt-2 flex items-center gap-1 text-xs font-medium', trendClass]">
      <span>{{ trendIcon }}</span>
      <span>{{ trendValue }}</span>
    </div>
  </div>
</template>
