<script setup lang="ts">
import { watch } from "vue";

const props = withDefaults(
  defineProps<{
    open: boolean;
    title?: string;
    maxWidth?: string;
  }>(),
  {
    title: "",
    maxWidth: "max-w-lg",
  },
);

const emit = defineEmits<{
  close: [];
}>();

function onOverlayClick(e: MouseEvent) {
  if ((e.target as HTMLElement).classList.contains("modal-overlay")) {
    emit("close");
  }
}

function onEsc(e: KeyboardEvent) {
  if (e.key === "Escape") emit("close");
}

watch(
  () => props.open,
  (isOpen) => {
    document.body.style.overflow = isOpen ? "hidden" : "";
  },
);
</script>

<template>
  <Teleport to="body">
    <Transition
      enter-active-class="duration-200 ease-out"
      enter-from-class="opacity-0"
      enter-to-class="opacity-100"
      leave-active-class="duration-150 ease-in"
      leave-from-class="opacity-100"
      leave-to-class="opacity-0"
    >
      <div v-if="open" class="modal-overlay" @click="onOverlayClick" @keydown="onEsc">
        <div :class="['modal-content', maxWidth]">
          <div v-if="title" class="mb-4 flex items-center justify-between">
            <h2 class="text-lg font-semibold text-[var(--color-foreground)]">{{ title }}</h2>
            <button class="btn-icon btn-ghost" @click="emit('close')">✕</button>
          </div>
          <slot />
        </div>
      </div>
    </Transition>
  </Teleport>
</template>
