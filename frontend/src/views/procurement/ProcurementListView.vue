<script setup lang="ts">
/**
 * ProcurementListView
 *
 * Procurement dashboard + request list with:
 * - Dashboard KPIs (total, pending, approved, overdue, value)
 * - Priority badges (Critical → Very Low)
 * - Status indicators
 * - Approve/Reject transitions
 */
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { procurementApi } from "@/services/procurement";
import { DataTable, SearchBar, FilterPanel, Pagination, StatusBadge, LoadingState, ErrorState, EmptyState, KPICard } from "@/components/ui";
import type { Column } from "@/components/ui/DataTable.vue";
import type { FilterConfig } from "@/types";
import type { ProcurementRequestListItem, ProcurementDashboard } from "@/types/procurement";

const router = useRouter();
const requests = ref<ProcurementRequestListItem[]>([]);
const dashboard = ref<ProcurementDashboard | null>(null);
const loading = ref(true);
const error = ref<string | null>(null);
const totalCount = ref(0);
const currentPage = ref(1);
const pageSize = ref(25);
const searchQuery = ref("");
const activeFilters = ref<Record<string, unknown>>({});

const filters: FilterConfig[] = [
  { key: "status", label: "Status", type: "select", options: [
    { value: "draft", label: "Draft" }, { value: "pending_approval", label: "Pending Approval" },
    { value: "approved", label: "Approved" }, { value: "ordered", label: "Ordered" },
    { value: "completed", label: "Completed" }, { value: "cancelled", label: "Cancelled" },
  ]},
  { key: "priority", label: "Priority", type: "select", options: [
    { value: "1", label: "Very High" }, { value: "2", label: "High" },
    { value: "3", label: "Medium" }, { value: "4", label: "Low" }, { value: "5", label: "Very Low" },
  ]},
];

const columns: Column[] = [
  { key: "request_number", label: "Request #", sortable: true, width: "120px" },
  { key: "title", label: "Title", sortable: true },
  { key: "status", label: "Status", sortable: true, align: "center", slot: "status" },
  { key: "priority", label: "Priority", sortable: true, align: "center", slot: "priority" },
  { key: "item_count", label: "Items", align: "center" },
  { key: "total_estimated_cost", label: "Est. Cost", sortable: true, align: "right", slot: "cost" },
  { key: "needed_by_date", label: "Needed By", sortable: true, align: "center" },
];

const priorityMap: Record<number, { label: string; class: string }> = {
  1: { label: "Very High", class: "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300" },
  2: { label: "High", class: "bg-orange-100 text-orange-700 dark:bg-orange-900/40 dark:text-orange-300" },
  3: { label: "Medium", class: "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/40 dark:text-yellow-300" },
  4: { label: "Low", class: "bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300" },
  5: { label: "Very Low", class: "bg-gray-100 text-gray-700 dark:bg-gray-700/50 dark:text-gray-300" },
};

function formatCurrency(v: number): string { return v > 0 ? `$${v.toLocaleString()}` : "—"; }

async function fetchAll() {
  loading.value = true; error.value = null;
  try {
    const [listData, dashData] = await Promise.all([
      procurementApi.list({ page: currentPage.value, page_size: pageSize.value, ...(searchQuery.value ? { search: searchQuery.value } : {}), ...activeFilters.value }),
      procurementApi.dashboard().catch(() => null),
    ]);
    requests.value = listData.results ?? []; totalCount.value = listData.count ?? 0;
    dashboard.value = dashData;
  } catch (err: any) { error.value = err.response?.data?.detail ?? "Failed to load procurement"; }
  finally { loading.value = false; }
}

function handleSearch(q: string) { searchQuery.value = q; currentPage.value = 1; fetchAll(); }
function handleFilterApply() { currentPage.value = 1; fetchAll(); }
function handleFilterReset() { activeFilters.value = {}; currentPage.value = 1; fetchAll(); }
function handlePageChange(page: number) { currentPage.value = page; fetchAll(); }
function handleRowClick(row: Record<string, unknown>) { router.push({ name: "procurement-detail", params: { id: String(row.id) } }); }

onMounted(fetchAll);
</script>

<template>
  <div class="space-y-6">
    <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="text-2xl font-bold text-[var(--color-foreground)]">Procurement</h1>
        <p class="text-sm text-[var(--color-muted)]">Manage procurement requests and supplier orders</p>
      </div>
    </div>

    <LoadingState v-if="loading" message="Loading procurement…" />
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchAll" />

    <template v-else>
      <!-- Dashboard KPIs -->
      <div v-if="dashboard" class="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
        <KPICard label="Total Requests" :value="dashboard.total_requests" icon="📋" color="primary" />
        <KPICard label="Pending" :value="dashboard.pending_count" icon="⏳" color="info" />
        <KPICard label="Approved" :value="dashboard.approved_count" icon="✅" color="success" />
        <KPICard label="Critical" :value="dashboard.critical_procurement_count" icon="🚨" color="danger" />
        <KPICard label="Overdue" :value="dashboard.overdue_count" icon="⏰" color="warning" />
        <KPICard label="Est. Value" :value="`$${dashboard.total_estimated_value.toLocaleString()}`" icon="💰" color="info" />
      </div>

      <!-- Search & Filters -->
      <div class="space-y-4">
        <SearchBar v-model="searchQuery" placeholder="Search by request number or title…" @search="handleSearch" />
        <FilterPanel v-model="activeFilters" :filters="filters" @apply="handleFilterApply" @reset="handleFilterReset" />
      </div>

      <EmptyState v-if="requests.length === 0" icon="📋" title="No procurement requests" message="Create procurement requests to track spare part orders." />

      <template v-else>
        <div class="card overflow-hidden p-0">
          <DataTable :columns="columns" :rows="requests" :loading="false" row-key="id" @row-click="handleRowClick">
            <template #status="{ row }">
              <StatusBadge :status="(row as ProcurementRequestListItem).status" />
            </template>
            <template #priority="{ row }">
              <span :class="[priorityMap[(row as ProcurementRequestListItem).priority]?.class ?? '', 'rounded px-1.5 py-0.5 text-[10px] font-bold']">
                {{ priorityMap[(row as ProcurementRequestListItem).priority]?.label ?? '—' }}
              </span>
            </template>
            <template #cost="{ row }">
              <span class="text-sm">{{ formatCurrency((row as ProcurementRequestListItem).total_estimated_cost) }}</span>
            </template>
          </DataTable>
        </div>
        <Pagination :total-items="totalCount" :current-page="currentPage" :per-page="pageSize" @update:current-page="handlePageChange" />
      </template>
    </template>
  </div>
</template>
