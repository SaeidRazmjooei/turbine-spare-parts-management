<script setup lang="ts">
/**
 * StatusBadge - renders a colored badge for any status value.
 *
 * Props:
 *   status  – the raw status string
 *   mapping – optional { [status]: "success" | "warning" | "danger" | "info" | "neutral" }
 *
 * If no mapping is provided, common statuses are auto-mapped.
 */
import { computed } from "vue";

const props = withDefaults(
  defineProps<{
    status: string;
    mapping?: Record<string, "success" | "warning" | "danger" | "info" | "neutral">;
    size?: "sm" | "md";
  }>(),
  {
    mapping: () => ({}),
    size: "sm",
  },
);

const DEFAULT_MAP: Record<string, string> = {
  active: "success",
  completed: "success",
  approved: "success",
  fully_available: "success",
  fully_redundant: "success",
  available: "success",
  yes: "success",
  true: "success",

  draft: "info",
  pending: "info",
  pending_approval: "info",
  ordered: "info",
  info: "info",

  inactive: "warning",
  partial: "warning",
  partially_available: "warning",
  partially_received: "warning",
  partially_redundant: "warning",
  warning: "warning",
  medium: "warning",
  low: "warning",

  error: "danger",
  failed: "danger",
  rejected: "danger",
  cancelled: "danger",
  not_available: "danger",
  no_redundancy: "danger",
  deficit: "danger",
  critical: "danger",
  out_of_stock: "danger",
  high: "danger",
  very_high: "danger",

  default: "neutral",
};

const variantClass = computed(() => {
  const map = { ...DEFAULT_MAP, ...props.mapping };
  const variant = map[props.status?.toLowerCase()] ?? "neutral";
  return `badge-${variant}`;
});

const label = computed(() => {
  if (!props.status) return "—";
  return props.status
    .replace(/_/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
});
</script>

<template>
  <span :class="[variantClass, { 'px-1.5 py-0.5 text-[10px]': size === 'sm' }]">
    {{ label }}
  </span>
</template>
