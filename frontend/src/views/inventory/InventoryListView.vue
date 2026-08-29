<script setup lang="ts">
/**
 * InventoryListView
 *
 * Displays inventory records with:
 * - On Hand, Reserved, Available, Damaged, Quarantine, Shortage
 * - Stock status indicators (Available, Partial, Out of Stock, Critical Shortage)
 * - Action buttons for Receive, Issue, Reserve, Release, Transfer, Adjust
 * - Confirmation dialogs for destructive operations
 */
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { inventoryApi } from "@/services/spare-parts";
import { DataTable, SearchBar, FilterPanel, Pagination, Modal, ConfirmDialog, LoadingState, ErrorState, EmptyState } from "@/components/ui";
import type { Column } from "@/components/ui/DataTable.vue";
import type { FilterConfig } from "@/types";
import type { InventoryListItem, StockOperationInput } from "@/types/spare-parts";

const router = useRouter();

// --- State ---
const records = ref<InventoryListItem[]>([]);
const loading = ref(true);
const error = ref<string | null>(null);
const totalCount = ref(0);
const currentPage = ref(1);
const pageSize = ref(25);
const searchQuery = ref("");
const activeFilters = ref<Record<string, unknown>>({});

// Action modal state
const showActionModal = ref(false);
const showConfirmDialog = ref(false);
const currentAction = ref("");
const selectedRecord = ref<InventoryListItem | null>(null);
const actionForm = ref<StockOperationInput & { to_inventory?: string; new_quantity?: number }>({
  quantity: 0, reference_number: "", notes: "", to_inventory: "", new_quantity: 0,
});
const actionLoading = ref(false);
const actionError = ref<string | null>(null);

const actionLabels: Record<string, string> = {
  receive: "📦 Receive Stock",
  issue: "📤 Issue Stock",
  reserve: "🔒 Reserve Stock",
  release: "🔓 Release Reservation",
  transfer: "🔄 Transfer Stock",
  adjust: "📝 Adjust Stock",
  return: "↩️ Return Stock",
  damage: "⚠️ Mark as Damaged",
  quarantine: "🔬 Quarantine Stock",
};

const destructiveActions = new Set(["issue", "damage", "quarantine", "adjust"]);

// --- Filters ---
const filters: FilterConfig[] = [
  {
    key: "warehouse",
    label: "Warehouse",
    type: "text",
    placeholder: "Filter by warehouse…",
  },
];

// --- Table columns ---
const columns: Column[] = [
  { key: "spare_part_number", label: "Part Number", sortable: true, width: "130px" },
  { key: "warehouse_code", label: "Warehouse", sortable: true, width: "100px" },
  { key: "quantity_on_hand", label: "On Hand", sortable: true, align: "center", slot: "on_hand" },
  { key: "reserved_quantity", label: "Reserved", sortable: true, align: "center" },
  { key: "available_quantity", label: "Available", sortable: true, align: "center", slot: "available" },
  { key: "damaged_quantity", label: "Damaged", sortable: true, align: "center", slot: "damaged" },
  { key: "quarantine_quantity", label: "Quarantine", sortable: true, align: "center", slot: "quarantine" },
  { key: "_status", label: "Stock Status", align: "center", slot: "stock_status" },
  { key: "_actions", label: "Actions", align: "center", slot: "actions" },
];

// --- Data fetching ---
async function fetchInventory(): Promise<void> {
  loading.value = true;
  error.value = null;
  try {
    const params: Record<string, unknown> = {
      page: currentPage.value,
      page_size: pageSize.value,
    };
    if (searchQuery.value) params.search = searchQuery.value;

    const data = await inventoryApi.list(params);
    records.value = data.results ?? [];
    totalCount.value = data.count ?? 0;
  } catch (err: any) {
    error.value = err.response?.data?.detail ?? "Failed to load inventory";
  } finally {
    loading.value = false;
  }
}

// --- Handlers ---
function handleSearch(q: string) { searchQuery.value = q; currentPage.value = 1; fetchInventory(); }
function handleFilterApply() { currentPage.value = 1; fetchInventory(); }
function handleFilterReset() { activeFilters.value = {}; currentPage.value = 1; fetchInventory(); }
function handlePageChange(page: number) { currentPage.value = page; fetchInventory(); }

function handleRowClick(row: Record<string, unknown>) {
  router.push({ name: "spare-part-detail", params: { id: String((row as unknown as InventoryListItem).spare_part) } });
}

// --- Stock actions ---
function openAction(action: string, record: InventoryListItem) {
  currentAction.value = action;
  selectedRecord.value = record;
  actionForm.value = { quantity: 0, reference_number: "", notes: "", to_inventory: "", new_quantity: 0 };
  actionError.value = null;

  if (destructiveActions.has(action)) {
    showConfirmDialog.value = true;
  } else {
    showActionModal.value = true;
  }
}

function confirmDestructive() {
  showConfirmDialog.value = false;
  showActionModal.value = true;
}

async function executeAction() {
  if (!selectedRecord.value) return;
  actionLoading.value = true;
  actionError.value = null;

  try {
    const id = selectedRecord.value.id;
    const data = actionForm.value;

    if (currentAction.value === "adjust") {
      await inventoryApi.adjust(id, { new_quantity: data.new_quantity ?? 0, reference_number: data.reference_number, notes: data.notes });
    } else if (currentAction.value === "transfer") {
      await inventoryApi.transfer(id, { to_inventory: data.to_inventory ?? "", quantity: data.quantity, reference_number: data.reference_number, notes: data.notes });
    } else {
      const fnMap: Record<string, (id: string, d: StockOperationInput) => Promise<any>> = {
        receive: inventoryApi.receive,
        issue: inventoryApi.issue,
        reserve: inventoryApi.reserve,
        release: inventoryApi.release,
        return: inventoryApi.returnStock,
        damage: inventoryApi.damage,
        quarantine: inventoryApi.quarantine,
      };
      const fn = fnMap[currentAction.value];
      if (fn) await fn(id, data);
    }

    showActionModal.value = false;
    fetchInventory();
  } catch (err: any) {
    actionError.value = err.response?.data?.detail ?? "Operation failed";
  } finally {
    actionLoading.value = false;
  }
}

// --- Stock status helpers ---
function stockStatus(record: InventoryListItem): { label: string; icon: string; class: string } {
  const available = record.available_quantity;
  if (available <= 0 && record.quantity_on_hand === 0) {
    return { label: "Out of Stock", icon: "🔴", class: "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300" };
  }
  if (available <= 0) {
    return { label: "Critical Shortage", icon: "🟠", class: "bg-orange-100 text-orange-700 dark:bg-orange-900/40 dark:text-orange-300" };
  }
  if (available < record.quantity_on_hand * 0.5) {
    return { label: "Partial Stock", icon: "🟡", class: "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/40 dark:text-yellow-300" };
  }
  return { label: "Available", icon: "🟢", class: "bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300" };
}

onMounted(fetchInventory);
</script>

<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="text-2xl font-bold text-[var(--color-foreground)]">Inventory</h1>
        <p class="text-sm text-[var(--color-muted)]">Stock levels, warehouse locations, and transactions</p>
      </div>
    </div>

    <!-- Search & Filters -->
    <div class="space-y-4">
      <SearchBar v-model="searchQuery" placeholder="Search by part number or warehouse…" @search="handleSearch" />
      <FilterPanel v-model="activeFilters" :filters="filters" @apply="handleFilterApply" @reset="handleFilterReset" />
    </div>

    <!-- States -->
    <LoadingState v-if="loading" message="Loading inventory…" />
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchInventory" />
    <EmptyState v-else-if="records.length === 0" icon="📦" title="No inventory records" message="Receive stock to start tracking inventory." />

    <!-- Table -->
    <template v-else>
      <div class="card overflow-hidden p-0">
        <DataTable :columns="columns" :rows="records" :loading="false" row-key="id" @row-click="handleRowClick">
          <template #on_hand="{ row }">
            <span class="font-bold text-[var(--color-foreground)]">{{ (row as InventoryListItem).quantity_on_hand }}</span>
          </template>
          <template #available="{ row }">
            <span class="font-bold" :class="(row as InventoryListItem).available_quantity > 0 ? 'text-green-600 dark:text-green-400' : 'text-red-600 dark:text-red-400'">
              {{ (row as InventoryListItem).available_quantity }}
            </span>
          </template>
          <template #damaged="{ row }">
            <span :class="(row as InventoryListItem).damaged_quantity > 0 ? 'text-orange-600 dark:text-orange-400' : ''">
              {{ (row as InventoryListItem).damaged_quantity }}
            </span>
          </template>
          <template #quarantine="{ row }">
            <span :class="(row as InventoryListItem).quarantine_quantity > 0 ? 'text-purple-600 dark:text-purple-400' : ''">
              {{ (row as InventoryListItem).quarantine_quantity }}
            </span>
          </template>
          <template #stock_status="{ row }">
            <div class="flex items-center justify-center gap-1.5">
              <span>{{ stockStatus(row as InventoryListItem).icon }}</span>
              <span :class="[stockStatus(row as InventoryListItem).class, 'rounded px-1.5 py-0.5 text-[10px] font-bold whitespace-nowrap']">
                {{ stockStatus(row as InventoryListItem).label }}
              </span>
            </div>
          </template>
          <template #actions="{ row }">
            <div class="flex items-center justify-center gap-1 flex-wrap" @click.stop>
              <button class="btn-ghost btn-sm text-green-600" title="Receive" @click="openAction('receive', row as InventoryListItem)">📥</button>
              <button class="btn-ghost btn-sm text-orange-600" title="Issue" @click="openAction('issue', row as InventoryListItem)">📤</button>
              <button class="btn-ghost btn-sm text-blue-600" title="Reserve" @click="openAction('reserve', row as InventoryListItem)">🔒</button>
              <button class="btn-ghost btn-sm text-purple-600" title="Transfer" @click="openAction('transfer', row as InventoryListItem)">🔄</button>
              <button class="btn-ghost btn-sm text-gray-500" title="Adjust" @click="openAction('adjust', row as InventoryListItem)">📝</button>
            </div>
          </template>
        </DataTable>
      </div>

      <Pagination :total-items="totalCount" :current-page="currentPage" :per-page="pageSize" @update:current-page="handlePageChange" />
    </template>

    <!-- Destructive Action Confirmation -->
    <ConfirmDialog
      :open="showConfirmDialog"
      title="Confirm Action"
      :message="`Are you sure you want to ${currentAction} stock for ${selectedRecord?.spare_part_number ?? ''}?`"
      :confirm-text="currentAction === 'issue' ? 'Issue' : 'Confirm'"
      :variant="currentAction === 'issue' ? 'danger' : 'warning'"
      @confirm="confirmDestructive"
      @cancel="showConfirmDialog = false"
    />

    <!-- Stock Action Modal -->
    <Modal :open="showActionModal" :title="actionLabels[currentAction] ?? 'Stock Action'" max-width="max-w-md" @close="showActionModal = false">
      <form class="space-y-4" @submit.prevent="executeAction">
        <div v-if="actionError" class="rounded-md bg-red-50 p-3 text-sm text-red-700 dark:bg-red-900/30 dark:text-red-300">
          {{ actionError }}
        </div>

        <div v-if="selectedRecord" class="rounded-md bg-[var(--color-table-header)] p-3 text-sm">
          <span class="text-[var(--color-muted)]">Part: </span>
          <span class="font-medium text-[var(--color-foreground)]">{{ selectedRecord.spare_part_number }}</span>
          <span class="mx-2 text-[var(--color-muted)]">|</span>
          <span class="text-[var(--color-muted)]">Warehouse: </span>
          <span class="font-medium text-[var(--color-foreground)]">{{ selectedRecord.warehouse_code }}</span>
        </div>

        <div class="form-group">
          <label class="label">{{ currentAction === 'adjust' ? 'New Quantity' : 'Quantity' }} *</label>
          <input
            v-model.number="currentAction === 'adjust' ? actionForm.new_quantity : actionForm.quantity"
            type="number"
            :min="currentAction === 'adjust' ? 0 : 1"
            class="input"
            required
          />
        </div>

        <div v-if="currentAction === 'transfer'" class="form-group">
          <label class="label">Destination Inventory ID *</label>
          <input v-model="actionForm.to_inventory" class="input" placeholder="UUID of destination inventory" required />
        </div>

        <div class="form-group">
          <label class="label">Reference Number</label>
          <input v-model="actionForm.reference_number" class="input" placeholder="e.g. PO-2024-001" />
        </div>

        <div class="form-group">
          <label class="label">Notes</label>
          <textarea v-model="actionForm.notes" rows="2" class="input" placeholder="Optional notes…" />
        </div>

        <div class="flex justify-end gap-3 border-t border-[var(--color-border)] pt-4">
          <button type="button" class="btn-secondary" @click="showActionModal = false">Cancel</button>
          <button type="submit" class="btn-primary" :disabled="actionLoading">
            {{ actionLoading ? "Processing…" : "Confirm" }}
          </button>
        </div>
      </form>
    </Modal>
  </div>
</template>
