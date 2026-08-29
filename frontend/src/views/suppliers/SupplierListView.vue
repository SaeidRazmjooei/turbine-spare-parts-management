<script setup lang="ts">
/**
 * SupplierListView
 *
 * Displays suppliers with search, filtering, rating, and parts count.
 */
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { suppliersApi } from "@/services/procurement";
import { DataTable, SearchBar, FilterPanel, Pagination, LoadingState, ErrorState, EmptyState, StatusBadge } from "@/components/ui";
import type { Column } from "@/components/ui/DataTable.vue";
import type { FilterConfig } from "@/types";
import type { SupplierListItem } from "@/types/procurement";

const router = useRouter();
const suppliers = ref<SupplierListItem[]>([]);
const loading = ref(true);
const error = ref<string | null>(null);
const totalCount = ref(0);
const currentPage = ref(1);
const pageSize = ref(25);
const searchQuery = ref("");
const activeFilters = ref<Record<string, unknown>>({});

const filters: FilterConfig[] = [
  { key: "active", label: "Active Only", type: "boolean", placeholder: "Show active only" },
  { key: "rating", label: "Min Rating", type: "select", options: [
    { value: "1", label: "1+" }, { value: "2", label: "2+" }, { value: "3", label: "3+" },
    { value: "4", label: "4+" }, { value: "5", label: "5" },
  ]},
];

const columns: Column[] = [
  { key: "code", label: "Code", sortable: true, width: "80px" },
  { key: "name", label: "Name", sortable: true },
  { key: "city", label: "City" },
  { key: "country", label: "Country" },
  { key: "rating", label: "Rating", sortable: true, align: "center", slot: "rating" },
  { key: "lead_time_days", label: "Lead Time", sortable: true, align: "center" },
  { key: "parts_count", label: "Parts", sortable: true, align: "center" },
  { key: "active", label: "Status", align: "center", slot: "status" },
];

async function fetchSuppliers() {
  loading.value = true; error.value = null;
  try {
    const params: Record<string, unknown> = { page: currentPage.value, page_size: pageSize.value };
    if (searchQuery.value) params.search = searchQuery.value;
    if (activeFilters.value.active !== undefined) params.active = activeFilters.value.active;
    const data = await suppliersApi.list(params);
    suppliers.value = data.results ?? []; totalCount.value = data.count ?? 0;
  } catch (err: any) { error.value = err.response?.data?.detail ?? "Failed to load suppliers"; }
  finally { loading.value = false; }
}

function handleSearch(q: string) { searchQuery.value = q; currentPage.value = 1; fetchSuppliers(); }
function handleFilterApply() { currentPage.value = 1; fetchSuppliers(); }
function handleFilterReset() { activeFilters.value = {}; currentPage.value = 1; fetchSuppliers(); }
function handlePageChange(page: number) { currentPage.value = page; fetchSuppliers(); }
function handleRowClick(row: Record<string, unknown>) { router.push({ name: "supplier-detail", params: { id: String(row.id) } }); }

function renderStars(rating: number): string { return "★".repeat(rating) + "☆".repeat(5 - rating); }

onMounted(fetchSuppliers);
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="text-2xl font-bold text-[var(--color-foreground)]">Suppliers</h1>
        <p class="text-sm text-[var(--color-muted)]">Manage supplier directory and parts sourcing</p>
      </div>
    </div>

    <div class="space-y-4">
      <SearchBar v-model="searchQuery" placeholder="Search suppliers by name, code, contact…" @search="handleSearch" />
      <FilterPanel v-model="activeFilters" :filters="filters" @apply="handleFilterApply" @reset="handleFilterReset" />
    </div>

    <LoadingState v-if="loading" message="Loading suppliers…" />
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchSuppliers" />
    <EmptyState v-else-if="suppliers.length === 0" icon="🤝" title="No suppliers" message="Add suppliers to track parts sourcing and procurement." />

    <template v-else>
      <div class="card overflow-hidden p-0">
        <DataTable :columns="columns" :rows="suppliers" :loading="false" row-key="id" @row-click="handleRowClick">
          <template #rating="{ row }">
            <span class="text-amber-500 text-sm">{{ renderStars((row as SupplierListItem).rating) }}</span>
          </template>
          <template #status="{ row }">
            <StatusBadge :status="(row as SupplierListItem).active ? 'active' : 'inactive'" />
          </template>
        </DataTable>
      </div>
      <Pagination :total-items="totalCount" :current-page="currentPage" :per-page="pageSize" @update:current-page="handlePageChange" />
    </template>
  </div>
</template>
