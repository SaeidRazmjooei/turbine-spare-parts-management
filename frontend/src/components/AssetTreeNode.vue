<script setup lang="ts">
/**
 * AssetTreeNode – recursive tree node for the asset hierarchy.
 * Renders equipment and its children, supporting expand/collapse.
 */
import type { HierarchyEquipment } from "@/types/turbines";

const props = withDefaults(
  defineProps<{
    node: HierarchyEquipment;
    expandedNodes: Set<string>;
    depth?: number;
  }>(),
  { depth: 0 },
);

const emit = defineEmits<{
  toggle: [id: string];
  select: [id: string];
}>();

function criticalityClass(level: number): string {
  if (level === 1) return "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300";
  if (level === 2) return "bg-orange-100 text-orange-700 dark:bg-orange-900/40 dark:text-orange-300";
  if (level === 3) return "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/40 dark:text-yellow-300";
  return "bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300";
}

function criticalityLabel(level: number): string {
  if (level === 1) return "Critical";
  if (level === 2) return "High";
  if (level === 3) return "Medium";
  return "Low";
}

function handleClick() {
  if (props.node.children.length > 0) {
    emit("toggle", props.node.id);
  }
  emit("select", props.node.id);
}
</script>

<template>
  <div>
    <div
      class="flex cursor-pointer items-center gap-2 rounded px-3 py-1.5 transition-colors hover:bg-[var(--color-table-row-hover)]"
      :style="{ paddingLeft: `${depth * 16 + 16}px` }"
      @click="handleClick"
    >
      <span v-if="node.children.length > 0" class="text-[10px] transition-transform" :class="expandedNodes.has(node.id) ? 'rotate-90' : ''">▶</span>
      <span v-else class="inline-block w-[10px]" />
      <span class="text-sm">⚙️</span>
      <span class="text-xs font-bold text-[var(--color-foreground)]">{{ node.equipment_tag }}</span>
      <span class="text-xs text-[var(--color-muted)]">{{ node.name }}</span>
      <span v-if="node.components_count > 0" class="text-[10px] text-[var(--color-muted)]">({{ node.components_count }} parts)</span>
      <span :class="[criticalityClass(node.criticality), 'ml-auto rounded px-1.5 py-0.5 text-[10px] font-bold']">
        {{ criticalityLabel(node.criticality) }}
      </span>
    </div>

    <!-- Children -->
    <div v-if="expandedNodes.has(node.id)" class="space-y-0.5">
      <AssetTreeNode
        v-for="child in node.children"
        :key="child.id"
        :node="child"
        :expanded-nodes="expandedNodes"
        :depth="depth + 1"
        @toggle="(id) => emit('toggle', id)"
        @select="(id) => emit('select', id)"
      />
      <div v-if="node.components_count > 0" class="flex items-center gap-2 py-1 text-[10px] text-[var(--color-muted)]" :style="{ paddingLeft: `${depth * 16 + 48}px` }">
        <span>🔩</span>
        <span>{{ node.components_count }} component(s)</span>
      </div>
    </div>
  </div>
</template>
