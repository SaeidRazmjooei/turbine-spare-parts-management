<script setup lang="ts">
/**
 * RepairKitDetailView
 *
 * Shows kit details with:
 * - Visual readiness indicator (donut/progress)
 * - Item availability with required vs available quantities
 * - Shortage items highlighted
 * - Warehouse availability check
 */
import { ref, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { repairKitsApi } from "@/services/procurement";
import { LoadingState, ErrorState, StatusBadge } from "@/components/ui";
import type { RepairKit, KitAvailabilityResult, KitItemAvailability } from "@/types/procurement";

const route = useRoute();
const router = useRouter();
const kitId = computed(() => route.params.id as string);

const kit = ref<RepairKit | null>(null);
const availability = ref<KitAvailabilityResult | null>(null);
const loading = ref(true);
const error = ref<string | null>(null);
const checkingAvailability = ref(false);

function readinessColor(score: number): string {
  if (score >= 90) return "text-green-600 dark:text-green-400";
  if (score >= 70) return "text-yellow-600 dark:text-yellow-400";
  if (score >= 50) return "text-orange-600 dark:text-orange-400";
  return "text-red-600 dark:text-red-400";
}

function readinessBg(score: number): string {
  if (score >= 90) return "bg-green-500";
  if (score >= 70) return "bg-yellow-500";
  if (score >= 50) return "bg-orange-500";
  return "bg-red-500";
}

const readinessScore = computed(() => {
  if (!availability.value) return 100;
  if (availability.value.total_parts_required === 0) return 100;
  return Math.round((availability.value.total_parts_available / availability.value.total_parts_required) * 100);
});

const readinessLabel = computed(() => {
  const score = readinessScore.value;
  if (score >= 90) return "Fully Available";
  if (score >= 50) return "Partially Available";
  if (score > 0) return "Low Availability";
  return "Not Available";
});

const readinessStatus = computed(() => {
  if (readinessScore.value >= 90) return "active";
  if (readinessScore.value >= 50) return "warning";
  return "out_of_stock";
});

function kitTypeLabel(type: string): string {
  return { repair: "🔧 Repair Kit", overhaul: "⚙️ Overhaul Kit", maintenance: "🛠️ Maintenance Kit", consumable: "📦 Consumable Kit" }[type] ?? type;
}

async function fetchKit() {
  loading.value = true; error.value = null;
  try {
    kit.value = await repairKitsApi.get(kitId.value);
  } catch (err: any) { error.value = err.response?.data?.detail ?? "Failed to load kit"; }
  finally { loading.value = false; }
}

async function checkAvailability() {
  checkingAvailability.value = true;
  try { availability.value = await repairKitsApi.availability(kitId.value); }
  catch { /* silent */ }
  finally { checkingAvailability.value = false; }
}

onMounted(() => { fetchKit(); checkAvailability(); });
</script>

<template>
  <div class="space-y-6">
    <LoadingState v-if="loading" message="Loading kit…" full-screen />
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchKit" />

    <template v-else-if="kit">
      <div class="flex items-center gap-2 text-sm text-[var(--color-muted)]">
        <router-link to="/repair-kits" class="hover:text-primary-600">Repair Kits</router-link>
        <span>/</span>
        <span class="text-[var(--color-foreground)] font-medium">{{ kit.part_number }}</span>
      </div>

      <!-- Header -->
      <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div class="flex items-center gap-4">
          <div class="flex h-14 w-14 items-center justify-center rounded-xl bg-amber-100 text-2xl dark:bg-amber-900/30">🛠️</div>
          <div>
            <div class="flex items-center gap-3">
              <h1 class="text-2xl font-bold text-[var(--color-foreground)]">{{ kit.part_number }}</h1>
              <StatusBadge :status="kit.active ? 'active' : 'inactive'" size="md" />
            </div>
            <p class="text-sm text-[var(--color-muted)]">{{ kit.name }} — {{ kitTypeLabel(kit.kit_type) }}</p>
          </div>
        </div>
        <button class="btn-secondary" @click="router.back()">← Back</button>
      </div>

      <!-- Readiness Indicator -->
      <div v-if="availability" class="card">
        <div class="flex items-center gap-8">
          <!-- Donut -->
          <div class="relative h-40 w-40 flex-shrink-0">
            <svg viewBox="0 0 36 36" class="h-full w-full -rotate-90">
              <circle cx="18" cy="18" r="15.9" fill="none" stroke-width="3" class="stroke-gray-200 dark:stroke-gray-700" />
              <circle cx="18" cy="18" r="15.9" fill="none" stroke-width="3" :class="readinessBg(readinessScore)"
                :stroke-dasharray="`${readinessScore} 100`" stroke-linecap="round" />
            </svg>
            <div class="absolute inset-0 flex flex-col items-center justify-center">
              <span :class="['text-3xl font-bold', readinessColor(readinessScore)]">{{ readinessScore }}%</span>
              <span class="text-[10px] text-[var(--color-muted)]">Ready</span>
            </div>
          </div>
          <div class="space-y-3">
            <div>
              <StatusBadge :status="readinessStatus" size="md" />
              <span class="ml-2 text-sm font-medium text-[var(--color-foreground)]">{{ readinessLabel }}</span>
            </div>
            <div class="grid grid-cols-3 gap-6 text-sm">
              <div><span class="text-[var(--color-muted)]">Required:</span> <span class="font-bold text-[var(--color-foreground)]">{{ availability.total_parts_required }}</span></div>
              <div><span class="text-[var(--color-muted)]">Available:</span> <span class="font-bold text-green-600 dark:text-green-400">{{ availability.total_parts_available }}</span></div>
              <div><span class="text-[var(--color-muted)]">Shortage:</span> <span class="font-bold" :class="availability.total_shortage > 0 ? 'text-red-600 dark:text-red-400' : 'text-green-600'">{{ availability.total_shortage }}</span></div>
            </div>
            <p class="text-xs text-[var(--color-muted)]">Warehouses checked: {{ availability.warehouses_checked.join(", ") || "All" }}</p>
          </div>
        </div>
      </div>

      <!-- Items Table -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">Kit Items ({{ kit.kit_items.length }})</h3>
        </div>
        <div v-if="kit.kit_items.length === 0" class="py-8 text-center text-sm text-[var(--color-muted)]">No items in this kit.</div>
        <div v-else class="overflow-x-auto">
          <table class="data-table">
            <thead>
              <tr>
                <th>Spare Part</th>
                <th class="text-center">Required</th>
                <th class="text-center">Available</th>
                <th class="text-center">Shortage</th>
                <th class="text-center">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in kit.kit_items" :key="item.id">
                <td class="font-medium text-[var(--color-foreground)]">{{ item.spare_part_number }}</td>
                <td class="text-center">{{ item.required_quantity }}</td>
                <td class="text-center">
                  <template v-if="availability">
                    {{ availability.items.find((i: KitItemAvailability) => i.spare_part_number === item.spare_part_number)?.available_quantity ?? "—" }}
                  </template>
                  <template v-else>—</template>
                </td>
                <td class="text-center font-bold">
                  <template v-if="availability">
                    <span :class="((availability.items.find((i: KitItemAvailability) => i.spare_part_number === item.spare_part_number)?.shortage ?? 0) > 0) ? 'text-red-600' : 'text-green-600'">
                      {{ availability.items.find((i: KitItemAvailability) => i.spare_part_number === item.spare_part_number)?.shortage ?? 0 }}
                    </span>
                  </template>
                  <template v-else>—</template>
                </td>
                <td class="text-center">
                  <template v-if="availability">
                    <StatusBadge :status="(availability.items.find((i: KitItemAvailability) => i.spare_part_number === item.spare_part_number)?.status) === 'available' ? 'active' : 'out_of_stock'" />
                  </template>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Shortages -->
      <div v-if="availability && availability.shortages.length > 0" class="card border-l-4 border-red-500">
        <h3 class="card-title mb-3 text-red-700 dark:text-red-400">⚠️ Shortages</h3>
        <div class="space-y-2">
          <div v-for="s in availability.shortages" :key="s.spare_part_id" class="flex items-center justify-between rounded-md bg-red-50 p-3 dark:bg-red-900/20">
            <div>
              <span class="font-medium text-[var(--color-foreground)]">{{ s.spare_part_number }}</span>
              <span class="ml-2 text-xs text-[var(--color-muted)]">{{ s.spare_part_description }}</span>
            </div>
            <div class="text-right">
              <span class="text-sm text-red-600 dark:text-red-400">Short {{ s.shortage }} units</span>
              <span class="ml-2 text-xs text-[var(--color-muted)]">(need {{ s.required_quantity }}, have {{ s.available_quantity }})</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Info -->
      <div class="card" v-if="kit.description">
        <h3 class="card-title mb-2">Description</h3>
        <p class="text-sm text-[var(--color-muted)]">{{ kit.description }}</p>
      </div>
    </template>
  </div>
</template>
