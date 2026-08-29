<script setup lang="ts">
import Modal from "./Modal.vue";

withDefaults(
  defineProps<{
    open: boolean;
    title?: string;
    message?: string;
    confirmText?: string;
    cancelText?: string;
    variant?: "danger" | "warning" | "info";
  }>(),
  {
    title: "Are you sure?",
    message: "This action cannot be undone.",
    confirmText: "Confirm",
    cancelText: "Cancel",
    variant: "danger",
  },
);

const emit = defineEmits<{
  confirm: [];
  cancel: [];
}>();

const variantClasses: Record<string, string> = {
  danger: "btn-danger",
  warning: "btn bg-amber-500 text-white hover:bg-amber-600",
  info: "btn-primary",
};
</script>

<template>
  <Modal :open="open" :title="title" @close="emit('cancel')">
    <p class="mb-6 text-sm text-[var(--color-muted)]">{{ message }}</p>
    <div class="flex justify-end gap-3">
      <button class="btn-secondary" @click="emit('cancel')">{{ cancelText }}</button>
      <button :class="variantClasses[variant]" @click="emit('confirm')">{{ confirmText }}</button>
    </div>
  </Modal>
</template>
