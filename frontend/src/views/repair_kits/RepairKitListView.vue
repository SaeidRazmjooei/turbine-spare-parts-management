<script setup lang="ts">
/**
 * RepairKitListView
 *
 * Displays repair kits with kit type, item count, and visual readiness indicators.
 * Supports search, filtering by kit type, and create/edit modals.
 */
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { repairKitsApi } from "@/services/procurement";
import { DataTable, SearchBar, FilterPanel, Pagination, StatusBadge, LoadingState, ErrorState, EmptyState } from "@/components/ui";
import type { Column } from "@/components/ui/DataTable.vue";
import type { FilterConfig } from "@/types";
import type { RepairKitListItem } from "@/types/procurement";

const router = useRouter();
const kits = ref<RepairKitListItem[]>([]);
const loading = ref(true);
const error = ref<string | null>(null);
const totalCount = ref(0);
const currentPage = ref(1);
const pageSize = ref(25);
const searchQuery = ref("");
const activeFilters = ref<Record<string, unknown>>({});


const filters: FilterConfig[] = [
  { key: "kit_type", label: "Kit Type", type: "select", options: [
    { value: "repair", label: "Repair Kit" }, { value: "overhaul", label: "Overhaul Kit" },
    { value: "maintenance", label: "Maintenance Kit" }, { value: "consumable", label: "Consumable Kit" },
  ]},
  { key: "active", label: "Active Only", type: "boolean", placeholder: "Show active only" },
];

const columns: Column[] = [
  { key: "part_number", label: "Kit Number", sortable: true, width: "120px" },
  { key: "name", label: "Kit Name", sortable: true },
  { key: "kit_type", label: "Type", sortable: true, align: "center", slot: "kit_type" },
  { key: "item_count", label: "Parts", sortable: true, align: "center" },
  { key: "active", label: "Status", align: "center", slot: "status" },
];

async function fetchKits() {
  loading.value = true; error.value = null;
  try {
    const params: Record<string, unknown> = { page: currentPage.value, page_size: pageSize.value };
    if (searchQuery.value) params.search = searchQuery.value;
    if (activeFilters.value.kit_type) params.kit_type = activeFilters.value.kit_type;
    if (activeFilters.value.active !== undefined) params.active = activeFilters.value.active;
    const data = await repairKitsApi.list(params);
    kits.value = data.results ?? []; totalCount.value = data.count ?? 0;
  } catch (err: any) { error.value = err.response?.data?.detail ?? "Failed to load kits"; }
  finally { loading.value = false; }
}

function handleSearch(q: string) { searchQuery.value = q; currentPage.value = 1; fetchKits(); }
function handleFilterApply() { currentPage.value = 1; fetchKits(); }
function handleFilterReset() { activeFilters.value = {}; currentPage.value = 1; fetchKits(); }
function handlePageChange(page: number) { currentPage.value = page; fetchKits(); }
function handleRowClick(row: Record<string, unknown>) { router.push({ name: "repair-kit-detail", params: { id: String(row.id) } }); }

function kitTypeLabel(type: string): string {
  return { repair: "🔧 Repair", overhaul: "⚙️ Overhaul", maintenance: "🛠️ Maintenance", consumable: "📦 Consumable" }[type] ?? type;
}
function kitTypeClass(type: string): string {
  return { repair: "bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300", overhaul: "bg-purple-100 text-purple-700 dark:bg-purple-900/40 dark:text-purple-300", maintenance: "bg-amber-100 text-amber-700 dark:bg-amber-900/40 dark:text-amber-300", consumable: "bg-gray-100 text-gray-700 dark:bg-gray-700/50 dark:text-gray-300" }[type] ?? "";
}



onMounted(fetchKits);
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="text-2xl font-bold text-[var(--color-foreground)]">Repair Kits</h1>
        <p class="text-sm text-[var(--color-muted)]">Manage repair, overhaul, maintenance, and consumable kits</p>
      </div>
    </div>

    <div class="space-y-4">
      <SearchBar v-model="searchQuery" placeholder="Search kits by name or number…" @search="handleSearch" />
      <FilterPanel v-model="activeFilters" :filters="filters" @apply="handleFilterApply" @reset="handleFilterReset" />
    </div>

    <LoadingState v-if="loading" message="Loading kits…" />
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchKits" />
    <EmptyState v-else-if="kits.length === 0" icon="🛠️" title="No repair kits" message="Create repair kits to group spare parts for maintenance procedures." />

    <template v-else>
      <div class="card overflow-hidden p-0">
        <DataTable :columns="columns" :rows="kits" :loading="false" row-key="id" @row-click="handleRowClick">
          <template #kit_type="{ row }">
            <span :class="[kitTypeClass((row as RepairKitListItem).kit_type), 'rounded px-1.5 py-0.5 text-[10px] font-bold']">
              {{ kitTypeLabel((row as RepairKitListItem).kit_type) }}
            </span>
          </template>
          <template #status="{ row }">
            <StatusBadge :status="(row as RepairKitListItem).active ? 'active' : 'inactive'" />
          </template>
        </DataTable>
      </div>
      <Pagination :total-items="totalCount" :current-page="currentPage" :per-page="pageSize" @update:current-page="handlePageChange" />
    </template>
  </div>
</template>
