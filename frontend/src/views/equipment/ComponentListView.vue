<script setup lang="ts">
/**
 * ComponentListView
 *
 * Displays all equipment components across the entire fleet
 * with search, filters, sorting, and pagination.
 */
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { componentsApi } from "@/services/turbines";
import { DataTable, SearchBar, FilterPanel, Pagination, LoadingState, ErrorState, EmptyState, StatusBadge } from "@/components/ui";
import type { Column } from "@/components/ui/DataTable.vue";
import type { FilterConfig } from "@/types";
import type { EquipmentComponent } from "@/types/turbines";

const router = useRouter();

// --- State ---
const componentList = ref<EquipmentComponent[]>([]);
const loading = ref(true);
const error = ref<string | null>(null);
const totalCount = ref(0);
const currentPage = ref(1);
const pageSize = ref(25);
const searchQuery = ref("");
const activeFilters = ref<Record<string, unknown>>({});

// --- Filters ---
const filters: FilterConfig[] = [
  {
    key: "criticality",
    label: "Criticality",
    type: "select",
    options: [
      { value: "1", label: "Critical" },
      { value: "2", label: "High" },
      { value: "3", label: "Medium" },
      { value: "4", label: "Low" },
    ],
  },
  {
    key: "repairable",
    label: "Repairable",
    type: "boolean",
    placeholder: "Show repairable only",
  },
  {
    key: "active",
    label: "Active Only",
    type: "boolean",
    placeholder: "Show active only",
  },
];

// --- Table columns ---
const columns: Column[] = [
  { key: "component_number", label: "Component #", sortable: true, width: "120px" },
  { key: "name", label: "Name", sortable: true },
  { key: "component_type", label: "Type", sortable: true },
  { key: "equipment_tag", label: "Equipment", sortable: true },
  { key: "manufacturer", label: "Manufacturer" },
  { key: "criticality", label: "Criticality", sortable: true, align: "center", slot: "criticality" },
  { key: "quantity_installed", label: "Qty", align: "center" },
  { key: "repairable", label: "Repairable", align: "center", slot: "repairable" },
];

// --- Data fetching ---
async function fetchComponents(): Promise<void> {
  loading.value = true;
  error.value = null;
  try {
    const params: Record<string, unknown> = {
      page: currentPage.value,
      page_size: pageSize.value,
    };
    if (searchQuery.value) params.search = searchQuery.value;
    if (activeFilters.value.criticality) params.criticality = activeFilters.value.criticality;
    if (activeFilters.value.repairable !== undefined) params.repairable = activeFilters.value.repairable;
    if (activeFilters.value.active !== undefined) params.active = activeFilters.value.active;

    const data = await componentsApi.list(params);
    componentList.value = data.results ?? [];
    totalCount.value = data.count ?? 0;
  } catch (err: any) {
    error.value = err.response?.data?.detail ?? "Failed to load components";
  } finally {
    loading.value = false;
  }
}

// --- Handlers ---
function handleSearch(q: string) {
  searchQuery.value = q;
  currentPage.value = 1;
  fetchComponents();
}

function handleFilterApply() {
  currentPage.value = 1;
  fetchComponents();
}

function handleFilterReset() {
  activeFilters.value = {};
  currentPage.value = 1;
  fetchComponents();
}

function handlePageChange(page: number) {
  currentPage.value = page;
  fetchComponents();
}

function handleRowClick(row: Record<string, unknown>) {
  // Navigate to the parent equipment detail
  const comp = row as unknown as EquipmentComponent;
  if (comp.equipment) {
    router.push({ name: "equipment-detail", params: { id: String(comp.equipment) } });
  }
}

function criticalityLabel(level: number): string {
  if (level === 1) return "Critical";
  if (level === 2) return "High";
  if (level === 3) return "Medium";
  return "Low";
}

function criticalityClass(level: number): string {
  if (level === 1) return "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300";
  if (level === 2) return "bg-orange-100 text-orange-700 dark:bg-orange-900/40 dark:text-orange-300";
  if (level === 3) return "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/40 dark:text-yellow-300";
  return "bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300";
}

// --- Lifecycle ---
onMounted(fetchComponents);
</script>

<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="text-2xl font-bold text-[var(--color-foreground)]">Components</h1>
        <p class="text-sm text-[var(--color-muted)]">All equipment components across the fleet</p>
      </div>
    </div>

    <!-- Search & Filters -->
    <div class="space-y-4">
      <SearchBar v-model="searchQuery" placeholder="Search components by number, name, type…" @search="handleSearch" />
      <FilterPanel v-model="activeFilters" :filters="filters" @apply="handleFilterApply" @reset="handleFilterReset" />
    </div>

    <!-- Loading / Error / Empty -->
    <LoadingState v-if="loading" message="Loading components…" />
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchComponents" />
    <EmptyState v-else-if="componentList.length === 0" icon="🔩" title="No components found" message="Components are defined within equipment records." />

    <!-- Table -->
    <template v-else>
      <div class="card overflow-hidden p-0">
        <DataTable :columns="columns" :rows="componentList" :loading="false" row-key="id" @row-click="handleRowClick">
          <template #criticality="{ row }">
            <span :class="[criticalityClass((row as EquipmentComponent).criticality), 'rounded px-1.5 py-0.5 text-[10px] font-bold']">
              {{ criticalityLabel((row as EquipmentComponent).criticality) }}
            </span>
          </template>
          <template #repairable="{ row }">
            <StatusBadge :status="(row as EquipmentComponent).repairable ? 'active' : 'inactive'" />
          </template>
        </DataTable>
      </div>

      <Pagination :total-items="totalCount" :current-page="currentPage" :per-page="pageSize" @update:current-page="handlePageChange" />
    </template>
  </div>
</template>
