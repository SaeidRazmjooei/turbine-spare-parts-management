<script setup lang="ts">
/**
 * Executive Dashboard
 *
 * Enterprise-grade dashboard displaying:
 * - Global KPIs with drill-down navigation
 * - Critical spare shortage warnings
 * - Turbine spare readiness scores
 * - Charts: discipline distribution, criticality, stock, procurement, inventory value
 *
 * All data from backend API — no business logic in Vue.
 */
import { ref, computed, onMounted } from "vue";
import { useRouter } from "vue-router";
import { dashboardApi } from "@/services/dashboard";
import { LoadingState, ErrorState, StatusBadge } from "@/components/ui";
import type { DashboardData } from "@/types/dashboard";

const router = useRouter();
const loading = ref(true);
const error = ref<string | null>(null);
const data = ref<DashboardData | null>(null);

// --- Data fetching ---
async function fetchDashboard(): Promise<void> {
  loading.value = true;
  error.value = null;
  try {
    data.value = await dashboardApi.get();
  } catch (err: any) {
    error.value = err.response?.data?.detail ?? "Failed to load dashboard";
  } finally {
    loading.value = false;
  }
}

// --- Navigation (drill-down) ---
function navigateTo(route: string, query?: Record<string, string>) {
  router.push({ path: route, query });
}

// --- Chart helpers ---
const maxChartValue = computed(() => {
  if (!data.value) return 1;
  const allValues = [
    ...data.value.chart_data.spare_parts_by_discipline.map((i) => i.value),
    ...data.value.chart_data.criticality_distribution.map((i) => i.value),
    ...data.value.chart_data.procurement_by_status.map((i) => i.value),
    ...data.value.chart_data.inventory_value_by_warehouse.map((i) => i.value),
  ];
  return Math.max(...allValues, 1);
});

function barWidth(value: number): string {
  return `${(value / maxChartValue.value) * 100}%`;
}

function formatCurrency(value: number): string {
  if (value >= 1_000_000) return `$${(value / 1_000_000).toFixed(1)}M`;
  if (value >= 1_000) return `$${(value / 1_000).toFixed(1)}K`;
  return `$${value.toFixed(0)}`;
}

function readinessColor(score: number): string {
  if (score >= 90) return "bg-green-500";
  if (score >= 70) return "bg-yellow-500";
  if (score >= 50) return "bg-orange-500";
  return "bg-red-500";
}

function readinessTextColor(score: number): string {
  if (score >= 90) return "text-green-700 dark:text-green-400";
  if (score >= 70) return "text-yellow-700 dark:text-yellow-400";
  if (score >= 50) return "text-orange-700 dark:text-orange-400";
  return "text-red-700 dark:text-red-400";
}

function statusBorderClass(status: string): string {
  if (status === "critical") return "border-l-4 border-red-500";
  if (status === "at_risk") return "border-l-4 border-orange-500";
  if (status === "warning") return "border-l-4 border-yellow-500";
  return "border-l-4 border-green-500";
}

onMounted(fetchDashboard);
</script>

<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-[var(--color-foreground)]">Executive Dashboard</h1>
        <p class="text-sm text-[var(--color-muted)]">Turbine spare parts & inventory overview</p>
      </div>
      <button class="btn-secondary btn-sm" @click="fetchDashboard">
        <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
        </svg>
        Refresh
      </button>
    </div>

    <LoadingState v-if="loading" message="Loading dashboard…" full-screen />
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchDashboard" />

    <template v-else-if="data">
      <!-- ========== CRITICAL WARNINGS ========== -->
      <div v-if="data.critical_warnings.length > 0" class="rounded-lg border-2 border-red-500 bg-red-50 p-4 dark:bg-red-900/20">
        <div class="flex items-center gap-3 mb-3">
          <span class="text-2xl">🚨</span>
          <div>
            <h2 class="text-lg font-bold text-red-700 dark:text-red-400">CRITICAL SPARE SHORTAGE</h2>
            <p class="text-sm text-red-600 dark:text-red-300">Turbines at risk due to unavailable critical shutdown spares</p>
          </div>
        </div>
        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
          <div
            v-for="warn in data.critical_warnings"
            :key="warn.id"
            class="cursor-pointer rounded-md border border-red-300 bg-white p-3 transition-colors hover:bg-red-100 dark:border-red-700 dark:bg-gray-800 dark:hover:bg-red-900/30"
            @click="navigateTo(`/turbines/${warn.id}`)"
          >
            <div class="flex items-center justify-between">
              <span class="font-bold text-red-700 dark:text-red-400">{{ warn.tag_number }}</span>
              <span class="text-xs text-red-600 dark:text-red-300">{{ warn.critical_shortages }} shortage(s)</span>
            </div>
            <p class="text-xs text-[var(--color-muted)]">{{ warn.name }}</p>
            <p class="mt-1 text-xs font-bold text-red-600 dark:text-red-400">TURBINE AT RISK</p>
          </div>
        </div>
      </div>

      <!-- ========== GLOBAL KPIs ========== -->
      <div class="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
        <div
          class="kpi-card cursor-pointer transition-shadow hover:shadow-md"
          @click="navigateTo('/turbines')"
        >
          <p class="kpi-label">Total Turbines</p>
          <p class="kpi-value text-2xl">{{ data.kpis.total_turbines }}</p>
          <p class="text-[10px] text-[var(--color-muted)]">Fleet assets</p>
        </div>
        <div
          class="kpi-card cursor-pointer transition-shadow hover:shadow-md"
          @click="navigateTo('/equipment')"
        >
          <p class="kpi-label">Total Equipment</p>
          <p class="kpi-value text-2xl">{{ data.kpis.total_equipment }}</p>
          <p class="text-[10px] text-[var(--color-muted)]">Active equipment</p>
        </div>
        <div
          class="kpi-card cursor-pointer transition-shadow hover:shadow-md"
          @click="navigateTo('/spare-parts')"
        >
          <p class="kpi-label">Spare Parts</p>
          <p class="kpi-value text-2xl">{{ data.kpis.total_spare_parts }}</p>
          <p class="text-[10px] text-[var(--color-muted)]">{{ data.kpis.critical_spare_parts }} critical</p>
        </div>
        <div
          class="kpi-card cursor-pointer transition-shadow hover:shadow-md"
          @click="navigateTo('/inventory')"
        >
          <p class="kpi-label">Inventory Value</p>
          <p class="kpi-value text-2xl">{{ formatCurrency(data.kpis.total_inventory_value) }}</p>
          <p class="text-[10px] text-[var(--color-muted)]">{{ data.kpis.total_on_hand }} units on hand</p>
        </div>
        <div
          class="kpi-card cursor-pointer transition-shadow hover:shadow-md"
          @click="navigateTo('/repair-kits')"
        >
          <p class="kpi-label">Repair Kits</p>
          <p class="kpi-value text-2xl">{{ data.kpis.repair_kits }}</p>
          <p class="text-[10px] text-[var(--color-muted)]">Kit configurations</p>
        </div>
      </div>

      <!-- Secondary KPIs -->
      <div class="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
        <div
          class="kpi-card cursor-pointer border-l-4 border-red-500 transition-shadow hover:shadow-md"
          @click="navigateTo('/spare-parts', { criticality_level: '1' })"
        >
          <p class="kpi-label">Critical Spares</p>
          <p class="kpi-value text-2xl text-red-600 dark:text-red-400">{{ data.kpis.critical_spare_parts }}</p>
        </div>
        <div
          class="kpi-card cursor-pointer border-l-4 border-orange-500 transition-shadow hover:shadow-md"
          @click="navigateTo('/inventory', { stock_status: 'out_of_stock' })"
        >
          <p class="kpi-label">Out of Stock</p>
          <p class="kpi-value text-2xl text-orange-600 dark:text-orange-400">{{ data.kpis.out_of_stock }}</p>
        </div>
        <div
          class="kpi-card cursor-pointer border-l-4 border-red-600 transition-shadow hover:shadow-md"
          @click="navigateTo('/spare-parts', { critical_shortage: 'true' })"
        >
          <p class="kpi-label">Critical Shortages</p>
          <p class="kpi-value text-2xl text-red-700 dark:text-red-400">{{ data.kpis.critical_shortages }}</p>
        </div>
        <div
          class="kpi-card cursor-pointer border-l-4 border-blue-500 transition-shadow hover:shadow-md"
          @click="navigateTo('/procurement')"
        >
          <p class="kpi-label">Procurement</p>
          <p class="kpi-value text-2xl">{{ data.kpis.procurement_requirements }}</p>
          <p class="text-[10px] text-[var(--color-muted)]">Active requests</p>
        </div>
        <div
          class="kpi-card cursor-pointer border-l-4 border-yellow-500 transition-shadow hover:shadow-md"
          @click="navigateTo('/inventory', { low_stock: 'true' })"
        >
          <p class="kpi-label">Low Stock</p>
          <p class="kpi-value text-2xl text-yellow-600 dark:text-yellow-400">{{ data.kpis.low_stock_items }}</p>
          <p class="text-[10px] text-[var(--color-muted)]">Below reorder point</p>
        </div>
      </div>

      <!-- ========== TURBINE READINESS ========== -->
      <div class="card">
        <div class="card-header">
          <h2 class="card-title">🌀 Turbine Spare Readiness</h2>
        </div>

        <div v-if="data.turbine_readiness.length === 0" class="py-8 text-center">
          <p class="text-sm text-[var(--color-muted)]">No turbine data available.</p>
        </div>

        <div v-else class="space-y-4">
          <div
            v-for="turbine in data.turbine_readiness"
            :key="turbine.id"
            :class="['rounded-lg border border-[var(--color-border)] bg-[var(--color-card)] p-4 cursor-pointer transition-shadow hover:shadow-md', statusBorderClass(turbine.readiness_status)]"
            @click="navigateTo(`/turbines/${turbine.id}`)"
          >
            <div class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <!-- Turbine info -->
              <div class="flex items-center gap-3">
                <span class="text-xl">🌀</span>
                <div>
                  <div class="flex items-center gap-2">
                    <span class="font-bold text-[var(--color-foreground)]">{{ turbine.tag_number }}</span>
                    <StatusBadge :status="turbine.status" size="sm" />
                  </div>
                  <p class="text-xs text-[var(--color-muted)]">{{ turbine.name }}</p>
                </div>
              </div>

              <!-- Readiness scores -->
              <div class="flex items-center gap-4 text-xs">
                <div class="text-center">
                  <p class="text-[var(--color-muted)]">Overall</p>
                  <p :class="['font-bold text-lg', readinessTextColor(turbine.overall)]">{{ turbine.overall }}%</p>
                </div>
                <div class="text-center">
                  <p class="text-[var(--color-muted)]">Mech</p>
                  <p :class="['font-bold', readinessTextColor(turbine.mechanical)]">{{ turbine.mechanical }}%</p>
                </div>
                <div class="text-center">
                  <p class="text-[var(--color-muted)]">I&C</p>
                  <p :class="['font-bold', readinessTextColor(turbine.instrumentation)]">{{ turbine.instrumentation }}%</p>
                </div>
                <div class="text-center">
                  <p class="text-[var(--color-muted)]">Piping</p>
                  <p :class="['font-bold', readinessTextColor(turbine.piping)]">{{ turbine.piping }}%</p>
                </div>
                <div class="text-center">
                  <p class="text-[var(--color-muted)]">Critical</p>
                  <p :class="['font-bold', readinessTextColor(turbine.critical_spare_readiness)]">{{ turbine.critical_spare_readiness }}%</p>
                </div>
                <div class="text-center">
                  <p class="text-[var(--color-muted)]">Shortages</p>
                  <p :class="['font-bold', turbine.critical_shortages > 0 ? 'text-red-600 dark:text-red-400' : 'text-green-600 dark:text-green-400']">
                    {{ turbine.critical_shortages }}
                  </p>
                </div>
              </div>
            </div>

            <!-- Readiness bar -->
            <div class="mt-3 h-2 w-full overflow-hidden rounded-full bg-gray-200 dark:bg-gray-700">
              <div
                :class="[readinessColor(turbine.overall), 'h-full rounded-full transition-all duration-500']"
                :style="{ width: `${turbine.overall}%` }"
              />
            </div>
          </div>
        </div>
      </div>

      <!-- ========== CHARTS ========== -->
      <div class="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <!-- Spare Parts by Discipline -->
        <div class="card">
          <h3 class="card-title mb-4">Spare Parts by Discipline</h3>
          <div class="space-y-2">
            <div v-for="item in data.chart_data.spare_parts_by_discipline" :key="item.label" class="flex items-center gap-3">
              <span class="w-32 truncate text-xs text-[var(--color-muted)]">{{ item.label }}</span>
              <div class="flex-1 h-5 overflow-hidden rounded bg-gray-100 dark:bg-gray-700">
                <div class="h-full rounded bg-blue-500 transition-all duration-500" :style="{ width: barWidth(item.value) }" />
              </div>
              <span class="w-10 text-right text-xs font-bold text-[var(--color-foreground)]">{{ item.value }}</span>
            </div>
            <div v-if="data.chart_data.spare_parts_by_discipline.length === 0" class="py-4 text-center text-sm text-[var(--color-muted)]">
              No data available
            </div>
          </div>
        </div>

        <!-- Criticality Distribution -->
        <div class="card">
          <h3 class="card-title mb-4">Criticality Distribution</h3>
          <div class="space-y-2">
            <div v-for="item in data.chart_data.criticality_distribution" :key="item.label" class="flex items-center gap-3">
              <span class="w-32 truncate text-xs text-[var(--color-muted)]">{{ item.label }}</span>
              <div class="flex-1 h-5 overflow-hidden rounded bg-gray-100 dark:bg-gray-700">
                <div
                  class="h-full rounded transition-all duration-500"
                  :class="item.label === 'Critical' ? 'bg-red-500' : item.label === 'High' ? 'bg-orange-500' : item.label === 'Medium' ? 'bg-yellow-500' : 'bg-green-500'"
                  :style="{ width: barWidth(item.value) }"
                />
              </div>
              <span class="w-10 text-right text-xs font-bold text-[var(--color-foreground)]">{{ item.value }}</span>
            </div>
          </div>
        </div>

        <!-- Stock Availability (Donut-style with CSS) -->
        <div class="card">
          <h3 class="card-title mb-4">Stock Availability</h3>
          <div class="flex items-center gap-8">
            <!-- Visual donut -->
            <div class="relative h-40 w-40 flex-shrink-0">
              <svg viewBox="0 0 36 36" class="h-full w-full -rotate-90">
                <circle cx="18" cy="18" r="15.9" fill="none" stroke-width="3" class="stroke-gray-200 dark:stroke-gray-700" />
                <circle
                  v-if="data.chart_data.stock_availability.on_hand > 0"
                  cx="18" cy="18" r="15.9" fill="none" stroke-width="3" class="stroke-green-500"
                  :stroke-dasharray="`${(data.chart_data.stock_availability.on_hand / Math.max(data.chart_data.stock_availability.on_hand + data.chart_data.stock_availability.reserved + data.chart_data.stock_availability.damaged + data.chart_data.stock_availability.quarantine, 1)) * 100} 100`"
                />
              </svg>
              <div class="absolute inset-0 flex flex-col items-center justify-center">
                <span class="text-2xl font-bold text-[var(--color-foreground)]">{{ data.chart_data.stock_availability.on_hand }}</span>
                <span class="text-[10px] text-[var(--color-muted)]">On Hand</span>
              </div>
            </div>
            <!-- Legend -->
            <div class="space-y-2 text-sm">
              <div class="flex items-center gap-2">
                <span class="h-3 w-3 rounded-full bg-green-500" />
                <span class="text-[var(--color-muted)]">On Hand:</span>
                <span class="font-bold text-[var(--color-foreground)]">{{ data.chart_data.stock_availability.on_hand }}</span>
              </div>
              <div class="flex items-center gap-2">
                <span class="h-3 w-3 rounded-full bg-blue-500" />
                <span class="text-[var(--color-muted)]">Reserved:</span>
                <span class="font-bold text-[var(--color-foreground)]">{{ data.chart_data.stock_availability.reserved }}</span>
              </div>
              <div class="flex items-center gap-2">
                <span class="h-3 w-3 rounded-full bg-orange-500" />
                <span class="text-[var(--color-muted)]">Damaged:</span>
                <span class="font-bold text-[var(--color-foreground)]">{{ data.chart_data.stock_availability.damaged }}</span>
              </div>
              <div class="flex items-center gap-2">
                <span class="h-3 w-3 rounded-full bg-purple-500" />
                <span class="text-[var(--color-muted)]">Quarantine:</span>
                <span class="font-bold text-[var(--color-foreground)]">{{ data.chart_data.stock_availability.quarantine }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Procurement by Status -->
        <div class="card">
          <h3 class="card-title mb-4">Procurement by Status</h3>
          <div class="space-y-2">
            <div v-for="item in data.chart_data.procurement_by_status" :key="item.label" class="flex items-center gap-3">
              <span class="w-32 truncate text-xs text-[var(--color-muted)]">{{ item.label }}</span>
              <div class="flex-1 h-5 overflow-hidden rounded bg-gray-100 dark:bg-gray-700">
                <div class="h-full rounded bg-indigo-500 transition-all duration-500" :style="{ width: barWidth(item.value) }" />
              </div>
              <span class="w-10 text-right text-xs font-bold text-[var(--color-foreground)]">{{ item.value }}</span>
            </div>
            <div v-if="data.chart_data.procurement_by_status.length === 0" class="py-4 text-center text-sm text-[var(--color-muted)]">
              No procurement data
            </div>
          </div>
        </div>
      </div>

      <!-- Inventory Value by Warehouse -->
      <div class="card">
        <h3 class="card-title mb-4">Inventory Value by Warehouse</h3>
        <div v-if="data.chart_data.inventory_value_by_warehouse.length === 0" class="py-4 text-center text-sm text-[var(--color-muted)]">
          No inventory data
        </div>
        <div v-else class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <div
            v-for="item in data.chart_data.inventory_value_by_warehouse"
            :key="item.label"
            class="rounded-lg border border-[var(--color-border)] p-4"
          >
            <div class="flex items-center justify-between">
              <span class="text-sm font-medium text-[var(--color-foreground)]">{{ item.label }}</span>
              <span class="text-lg font-bold text-[var(--color-foreground)]">{{ formatCurrency(item.value) }}</span>
            </div>
            <p class="mt-1 text-xs text-[var(--color-muted)]">{{ item.count }} records</p>
            <div class="mt-2 h-2 overflow-hidden rounded-full bg-gray-100 dark:bg-gray-700">
              <div
                class="h-full rounded-full bg-primary-500 transition-all duration-500"
                :style="{ width: `${(item.value / Math.max(...data.chart_data.inventory_value_by_warehouse.map(i => i.value), 1)) * 100}%` }"
              />
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>
