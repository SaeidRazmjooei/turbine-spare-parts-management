<script setup lang="ts">
/**
 * SparePartListView
 *
 * Advanced data table for spare parts with:
 * - Part Number, Description, Equipment, Discipline, Criticality
 * - Required, Available, Shortage, Stock Status, Lead Time
 * - Search, filters (turbine, discipline, equipment, criticality, stock status, repairable, supplier)
 * - Sorting, pagination, create/edit modals
 */
import { ref, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import { sparePartsApi } from "@/services/spare-parts";
import { DataTable, SearchBar, FilterPanel, Pagination, Modal, StatusBadge, LoadingState, ErrorState, EmptyState, ConfirmDialog } from "@/components/ui";
import type { Column } from "@/components/ui/DataTable.vue";
import type { FilterConfig } from "@/types";
import type { SparePartListItem, SparePartFormData } from "@/types/spare-parts";

const router = useRouter();

// --- State ---
const parts = ref<SparePartListItem[]>([]);
const loading = ref(true);
const error = ref<string | null>(null);
const totalCount = ref(0);
const currentPage = ref(1);
const pageSize = ref(25);
const searchQuery = ref("");
const activeFilters = ref<Record<string, unknown>>({});

// Modal state
const showCreateModal = ref(false);
const showEditModal = ref(false);
const showDeleteConfirm = ref(false);
const selectedPart = ref<SparePartListItem | null>(null);
const formLoading = ref(false);
const formErrors = ref<Record<string, string[]>>({});

const formData = reactive<SparePartFormData>({
  part_number: "",
  description: "",
  short_description: "",
  manufacturer: "",
  oem: "",
  manufacturer_part_number: "",
  material: "",
  specification: "",
  model: "",
  unit: "ea",
  discipline: null,
  component: null,
  required_quantity: 0,
  minimum_stock: 0,
  maximum_stock: 0,
  safety_stock: 0,
  reorder_point: 0,
  lead_time_days: 0,
  preferred_supplier: null,
  unit_price: 0,
  currency: "USD",
  criticality_level: null,
  shutdown_impact: "no_immediate_impact",
  safety_impact: false,
  production_impact: false,
  repairable: false,
  replacement_strategy: "direct",
  active: true,
});

// --- Filters ---
const filters: FilterConfig[] = [
  {
    key: "criticality_level",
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
    key: "active",
    label: "Active Only",
    type: "boolean",
    placeholder: "Show active only",
  },
  {
    key: "repairable",
    label: "Repairable",
    type: "boolean",
    placeholder: "Show repairable only",
  },
  {
    key: "obsolete",
    label: "Include Obsolete",
    type: "boolean",
    placeholder: "Include obsolete parts",
  },
];

// --- Table columns ---
const columns: Column[] = [
  { key: "part_number", label: "Part Number", sortable: true, width: "130px" },
  { key: "short_description", label: "Description", sortable: true },
  { key: "equipment_tag", label: "Equipment", sortable: false },
  { key: "discipline_name", label: "Discipline", sortable: false },
  { key: "criticality_name", label: "Criticality", sortable: true, align: "center", slot: "criticality" },
  { key: "manufacturer", label: "Manufacturer", sortable: true },
  { key: "lead_time_days", label: "Lead Time", sortable: true, align: "center" },
  { key: "unit_price", label: "Price", sortable: true, align: "right", slot: "price" },
  { key: "active", label: "Status", align: "center", slot: "status" },
  { key: "_actions", label: "", align: "center", width: "100px", slot: "actions" },
];

// --- Data fetching ---
async function fetchParts(): Promise<void> {
  loading.value = true;
  error.value = null;
  try {
    const params: Record<string, unknown> = {
      page: currentPage.value,
      page_size: pageSize.value,
    };
    if (searchQuery.value) params.search = searchQuery.value;
    if (activeFilters.value.criticality_level) params.criticality_level = activeFilters.value.criticality_level;
    if (activeFilters.value.active !== undefined) params.active = activeFilters.value.active;
    if (activeFilters.value.repairable !== undefined) params.repairable = activeFilters.value.repairable;
    if (activeFilters.value.obsolete !== undefined) params.obsolete = activeFilters.value.obsolete;

    const data = await sparePartsApi.list(params);
    parts.value = data.results ?? [];
    totalCount.value = data.count ?? 0;
  } catch (err: any) {
    error.value = err.response?.data?.detail ?? "Failed to load spare parts";
  } finally {
    loading.value = false;
  }
}

// --- Handlers ---
function handleSearch(q: string) {
  searchQuery.value = q;
  currentPage.value = 1;
  fetchParts();
}

function handleFilterApply() {
  currentPage.value = 1;
  fetchParts();
}

function handleFilterReset() {
  activeFilters.value = {};
  currentPage.value = 1;
  fetchParts();
}

function handlePageChange(page: number) {
  currentPage.value = page;
  fetchParts();
}

function handleRowClick(row: Record<string, unknown>) {
  router.push({ name: "spare-part-detail", params: { id: String(row.id) } });
}

function resetForm() {
  Object.assign(formData, {
    part_number: "", description: "", short_description: "", manufacturer: "",
    oem: "", manufacturer_part_number: "", material: "", specification: "",
    model: "", unit: "ea", discipline: null, component: null,
    required_quantity: 0, minimum_stock: 0, maximum_stock: 0, safety_stock: 0,
    reorder_point: 0, lead_time_days: 0, preferred_supplier: null,
    unit_price: 0, currency: "USD", criticality_level: null,
    shutdown_impact: "no_immediate_impact", safety_impact: false,
    production_impact: false, repairable: false, replacement_strategy: "direct",
    active: true,
  });
  formErrors.value = {};
}

function openCreateModal() { resetForm(); showCreateModal.value = true; }

function openEditModal(row: Record<string, unknown>) {
  selectedPart.value = row as unknown as SparePartListItem;
  sparePartsApi.get(String(row.id)).then((part) => {
    Object.assign(formData, {
      part_number: part.part_number, description: part.description,
      short_description: part.short_description, manufacturer: part.manufacturer,
      oem: part.oem, manufacturer_part_number: part.manufacturer_part_number,
      material: part.material, specification: part.specification, model: part.model,
      unit: part.unit, discipline: part.discipline, component: part.component,
      required_quantity: part.required_quantity, minimum_stock: part.minimum_stock,
      maximum_stock: part.maximum_stock, safety_stock: part.safety_stock,
      reorder_point: part.reorder_point, lead_time_days: part.lead_time_days,
      preferred_supplier: part.preferred_supplier, unit_price: part.unit_price,
      currency: part.currency, criticality_level: part.criticality_level,
      shutdown_impact: part.shutdown_impact, safety_impact: part.safety_impact,
      production_impact: part.production_impact, repairable: part.repairable,
      replacement_strategy: part.replacement_strategy, active: part.active,
    });
    showEditModal.value = true;
  });
}

async function handleCreate() {
  formLoading.value = true; formErrors.value = {};
  try { await sparePartsApi.create(formData); showCreateModal.value = false; fetchParts(); }
  catch (err: any) { formErrors.value = err.response?.data?.errors ?? {}; }
  finally { formLoading.value = false; }
}

async function handleUpdate() {
  if (!selectedPart.value) return;
  formLoading.value = true; formErrors.value = {};
  try { await sparePartsApi.update(selectedPart.value.id, formData); showEditModal.value = false; fetchParts(); }
  catch (err: any) { formErrors.value = err.response?.data?.errors ?? {}; }
  finally { formLoading.value = false; }
}

function openDeleteConfirm(row: Record<string, unknown>) {
  selectedPart.value = row as unknown as SparePartListItem;
  showDeleteConfirm.value = true;
}

async function handleDelete() {
  if (!selectedPart.value) return;
  try { await sparePartsApi.delete(selectedPart.value.id); showDeleteConfirm.value = false; selectedPart.value = null; fetchParts(); }
  catch { /* silent */ }
}

function criticalityClass(level: string | null): string {
  if (!level) return "bg-gray-100 text-gray-700 dark:bg-gray-700/50 dark:text-gray-300";
  const n = Number(level);
  if (n === 1) return "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300";
  if (n === 2) return "bg-orange-100 text-orange-700 dark:bg-orange-900/40 dark:text-orange-300";
  if (n === 3) return "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/40 dark:text-yellow-300";
  return "bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300";
}

function criticalityLabel(level: string | null): string {
  if (!level) return "—";
  const n = Number(level);
  if (n === 1) return "Critical";
  if (n === 2) return "High";
  if (n === 3) return "Medium";
  return "Low";
}

onMounted(fetchParts);
</script>

<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="text-2xl font-bold text-[var(--color-foreground)]">Spare Parts</h1>
        <p class="text-sm text-[var(--color-muted)]">Manage spare parts, stock levels, and alternatives</p>
      </div>
      <button class="btn-primary" @click="openCreateModal">
        <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
        </svg>
        Add Spare Part
      </button>
    </div>

    <!-- Search & Filters -->
    <div class="space-y-4">
      <SearchBar v-model="searchQuery" placeholder="Search by part number, description, manufacturer…" @search="handleSearch" />
      <FilterPanel v-model="activeFilters" :filters="filters" @apply="handleFilterApply" @reset="handleFilterReset" />
    </div>

    <!-- States -->
    <LoadingState v-if="loading" message="Loading spare parts…" />
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchParts" />
    <EmptyState v-else-if="parts.length === 0" icon="🔧" title="No spare parts found" message="Add spare parts to track inventory and procurement." />

    <!-- Table -->
    <template v-else>
      <div class="card overflow-hidden p-0">
        <DataTable :columns="columns" :rows="parts" :loading="false" row-key="id" @row-click="handleRowClick">
          <template #criticality="{ row }">
            <span :class="[criticalityClass((row as SparePartListItem).criticality_level), 'rounded px-1.5 py-0.5 text-[10px] font-bold']">
              {{ criticalityLabel((row as SparePartListItem).criticality_level) }}
            </span>
          </template>
          <template #price="{ row }">
            <span class="text-sm">{{ (row as SparePartListItem).unit_price > 0 ? `$${(row as SparePartListItem).unit_price.toLocaleString()}` : '—' }}</span>
          </template>
          <template #status="{ row }">
            <StatusBadge :status="(row as SparePartListItem).active ? 'active' : 'inactive'" />
          </template>
          <template #actions="{ row }">
            <div class="flex items-center justify-center gap-1">
              <button class="btn-ghost btn-sm" @click.stop="openEditModal(row)">Edit</button>
              <button class="btn-ghost btn-sm text-red-500" @click.stop="openDeleteConfirm(row)">Delete</button>
            </div>
          </template>
        </DataTable>
      </div>

      <Pagination :total-items="totalCount" :current-page="currentPage" :per-page="pageSize" @update:current-page="handlePageChange" />
    </template>

    <!-- Create Modal -->
    <Modal :open="showCreateModal" title="Add Spare Part" max-width="max-w-2xl" @close="showCreateModal = false">
      <form class="space-y-4" @submit.prevent="handleCreate">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div class="form-group">
            <label class="label">Part Number *</label>
            <input v-model="formData.part_number" class="input" placeholder="e.g. BRG-001" required />
            <p v-if="formErrors.part_number" class="text-xs text-red-500">{{ formErrors.part_number[0] }}</p>
          </div>
          <div class="form-group">
            <label class="label">Short Description *</label>
            <input v-model="formData.short_description" class="input" placeholder="e.g. Main Bearing" required />
          </div>
          <div class="form-group">
            <label class="label">Manufacturer</label>
            <input v-model="formData.manufacturer" class="input" />
          </div>
          <div class="form-group">
            <label class="label">OEM</label>
            <input v-model="formData.oem" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Unit</label>
            <select v-model="formData.unit" class="select">
              <option value="ea">Each (ea)</option>
              <option value="kg">Kilogram (kg)</option>
              <option value="m">Meter (m)</option>
              <option value="l">Liter (l)</option>
              <option value="set">Set</option>
            </select>
          </div>
          <div class="form-group">
            <label class="label">Lead Time (days)</label>
            <input v-model.number="formData.lead_time_days" type="number" min="0" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Unit Price</label>
            <input v-model.number="formData.unit_price" type="number" step="0.01" min="0" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Required Quantity</label>
            <input v-model.number="formData.required_quantity" type="number" min="0" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Minimum Stock</label>
            <input v-model.number="formData.minimum_stock" type="number" min="0" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Maximum Stock</label>
            <input v-model.number="formData.maximum_stock" type="number" min="0" class="input" />
          </div>
        </div>
        <div class="form-group">
          <label class="label">Description</label>
          <textarea v-model="formData.description" rows="2" class="input" />
        </div>
        <div class="flex justify-end gap-3 border-t border-[var(--color-border)] pt-4">
          <button type="button" class="btn-secondary" @click="showCreateModal = false">Cancel</button>
          <button type="submit" class="btn-primary" :disabled="formLoading">
            {{ formLoading ? "Creating…" : "Create" }}
          </button>
        </div>
      </form>
    </Modal>

    <!-- Edit Modal -->
    <Modal :open="showEditModal" title="Edit Spare Part" max-width="max-w-2xl" @close="showEditModal = false">
      <form class="space-y-4" @submit.prevent="handleUpdate">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div class="form-group">
            <label class="label">Part Number *</label>
            <input v-model="formData.part_number" class="input" required />
          </div>
          <div class="form-group">
            <label class="label">Short Description *</label>
            <input v-model="formData.short_description" class="input" required />
          </div>
          <div class="form-group">
            <label class="label">Manufacturer</label>
            <input v-model="formData.manufacturer" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Lead Time (days)</label>
            <input v-model.number="formData.lead_time_days" type="number" min="0" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Unit Price</label>
            <input v-model.number="formData.unit_price" type="number" step="0.01" min="0" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Required Quantity</label>
            <input v-model.number="formData.required_quantity" type="number" min="0" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Minimum Stock</label>
            <input v-model.number="formData.minimum_stock" type="number" min="0" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Maximum Stock</label>
            <input v-model.number="formData.maximum_stock" type="number" min="0" class="input" />
          </div>
        </div>
        <div class="flex justify-end gap-3 border-t border-[var(--color-border)] pt-4">
          <button type="button" class="btn-secondary" @click="showEditModal = false">Cancel</button>
          <button type="submit" class="btn-primary" :disabled="formLoading">
            {{ formLoading ? "Saving…" : "Save Changes" }}
          </button>
        </div>
      </form>
    </Modal>

    <!-- Delete Confirm -->
    <ConfirmDialog
      :open="showDeleteConfirm"
      title="Delete Spare Part"
      :message="`Are you sure you want to delete ${selectedPart?.part_number ?? ''}?`"
      confirm-text="Delete"
      variant="danger"
      @confirm="handleDelete"
      @cancel="showDeleteConfirm = false"
    />
  </div>
</template>
