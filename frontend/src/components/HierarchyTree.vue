<script setup lang="ts">
/**
 * HierarchyTree
 *
 * Interactive tree view for the asset hierarchy:
 * Turbine → System → Equipment → Component
 *
 * Supports expand/collapse, click navigation, and visual criticality indicators.
 */
import { ref } from "vue";
import AssetTreeNode from "@/components/AssetTreeNode.vue";
import StatusBadge from "@/components/ui/StatusBadge.vue";
import type { TurbineHierarchy } from "@/types/turbines";

const props = withDefaults(
  defineProps<{
    hierarchy: TurbineHierarchy | null;
    loading?: boolean;
  }>(),
  { loading: false },
);

const emit = defineEmits<{
  selectEquipment: [id: string];
}>();

// Expanded state tracking
const expandedSystems = ref<Set<string>>(new Set());
const expandedEquipment = ref<Set<string>>(new Set());

function toggleSystem(id: string) {
  if (expandedSystems.value.has(id)) {
    expandedSystems.value.delete(id);
  } else {
    expandedSystems.value.add(id);
  }
}

function toggleEquipment(id: string) {
  if (expandedEquipment.value.has(id)) {
    expandedEquipment.value.delete(id);
  } else {
    expandedEquipment.value.add(id);
  }
}

function expandAll() {
  if (!props.hierarchy) return;
  props.hierarchy.systems.forEach((s) => {
    expandedSystems.value.add(s.id);
    s.equipment.forEach((e) => expandedEquipment.value.add(e.id));
  });
}

function collapseAll() {
  expandedSystems.value.clear();
  expandedEquipment.value.clear();
}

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
</script>

<template>
  <div class="space-y-3">
    <!-- Controls -->
    <div class="flex items-center gap-2">
      <button class="btn-secondary btn-sm" @click="expandAll">Expand All</button>
      <button class="btn-secondary btn-sm" @click="collapseAll">Collapse All</button>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="py-8 text-center">
      <svg class="mx-auto h-6 w-6 animate-spin text-primary-500" viewBox="0 0 24 24" fill="none">
        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" />
        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
      </svg>
      <p class="mt-2 text-sm text-[var(--color-muted)]">Loading hierarchy…</p>
    </div>

    <!-- Empty -->
    <div v-else-if="!hierarchy || hierarchy.systems.length === 0" class="py-8 text-center">
      <p class="text-sm text-[var(--color-muted)]">No hierarchy data available.</p>
    </div>

    <!-- Tree -->
    <div v-else class="space-y-1">
      <!-- Turbine root -->
      <div class="flex items-center gap-2 rounded-lg bg-primary-50 px-4 py-3 dark:bg-primary-900/20">
        <span class="text-lg">🌀</span>
        <div>
          <span class="font-bold text-[var(--color-foreground)]">{{ hierarchy.turbine.tag_number }}</span>
          <span class="ml-2 text-sm text-[var(--color-muted)]">{{ hierarchy.turbine.name }}</span>
        </div>
        <StatusBadge :status="hierarchy.turbine.status" size="sm" />
      </div>

      <!-- Systems -->
      <div v-for="system in hierarchy.systems" :key="system.id" class="ml-4">
        <div
          class="flex cursor-pointer items-center gap-2 rounded-lg px-3 py-2 transition-colors hover:bg-[var(--color-table-row-hover)]"
          @click="toggleSystem(system.id)"
        >
          <span class="text-xs transition-transform" :class="expandedSystems.has(system.id) ? 'rotate-90' : ''">▶</span>
          <span class="text-sm">🔗</span>
          <span class="font-medium text-[var(--color-foreground)]">{{ system.tag_number || system.name }}</span>
          <span class="text-xs text-[var(--color-muted)]">{{ system.name }}</span>
          <span v-if="system.discipline" class="badge-info ml-1 text-[10px]">{{ system.discipline }}</span>
          <span :class="[criticalityClass(system.criticality), 'ml-auto rounded px-1.5 py-0.5 text-[10px] font-bold']">
            {{ criticalityLabel(system.criticality) }}
          </span>
        </div>

        <!-- Equipment (children of system) -->
        <div v-if="expandedSystems.has(system.id)" class="ml-4 space-y-0.5">
          <div v-if="system.equipment.length === 0" class="py-2 pl-8 text-xs text-[var(--color-muted)]">
            No equipment in this system.
          </div>
          <AssetTreeNode
            v-for="equip in system.equipment"
            :key="equip.id"
            :node="equip"
            :expanded-nodes="expandedEquipment"
            @toggle="toggleEquipment"
            @select="(id) => emit('selectEquipment', id)"
          />
        </div>
      </div>
    </div>
  </div>
</template>
