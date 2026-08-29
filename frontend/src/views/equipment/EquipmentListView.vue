<script setup lang="ts">
/**
 * EquipmentListView
 *
 * Displays a filterable, searchable, sortable data table of all equipment
 * with quick-create and quick-edit modals.
 */
import { ref, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import { equipmentApi, systemsApi, disciplinesApi } from "@/services/turbines";
import { DataTable, SearchBar, FilterPanel, Pagination, Modal, StatusBadge, LoadingState, ErrorState, EmptyState, ConfirmDialog } from "@/components/ui";
import type { Column } from "@/components/ui/DataTable.vue";
import type { FilterConfig } from "@/types";
import type { EquipmentListItem, EquipmentFormData, TurbineSystem, Discipline } from "@/types/turbines";

const router = useRouter();

// --- State ---
const equipmentList = ref<EquipmentListItem[]>([]);
const loading = ref(true);
const error = ref<string | null>(null);
const totalCount = ref(0);
const currentPage = ref(1);
const pageSize = ref(25);
const searchQuery = ref("");
const activeFilters = ref<Record<string, unknown>>({});

// Reference data
const systems = ref<TurbineSystem[]>([]);
const disciplines = ref<Discipline[]>([]);

// Modal state
const showCreateModal = ref(false);
const showEditModal = ref(false);
const showDeleteConfirm = ref(false);
const selectedEquipment = ref<EquipmentListItem | null>(null);
const formLoading = ref(false);
const formErrors = ref<Record<string, string[]>>({});

const formData = reactive<EquipmentFormData>({
  system: "",
  parent_equipment: null,
  equipment_tag: "",
  name: "",
  equipment_type: "",
  manufacturer: "",
  model: "",
  serial_number: "",
  quantity_installed: 1,
  quantity_required: 1,
  standby_quantity: 0,
  redundancy_enabled: false,
  criticality: 3,
  shutdown_impact: "no_immediate_impact",
  description: "",
  active: true,
});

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
    key: "active",
    label: "Active Only",
    type: "boolean",
    placeholder: "Show active only",
  },
  {
    key: "system",
    label: "System",
    type: "text",
    placeholder: "Filter by system…",
  },
];

// --- Table columns ---
const columns: Column[] = [
  { key: "equipment_tag", label: "Tag", sortable: true, width: "120px" },
  { key: "name", label: "Name", sortable: true },
  { key: "equipment_type", label: "Type", sortable: true },
  { key: "manufacturer", label: "Manufacturer" },
  { key: "system_name", label: "System", sortable: true },
  { key: "criticality", label: "Criticality", sortable: true, align: "center", slot: "criticality" },
  { key: "quantity_installed", label: "Qty", align: "center" },
  { key: "component_count", label: "Parts", align: "center" },
  { key: "active", label: "Status", align: "center", slot: "active" },
  { key: "_actions", label: "", align: "center", width: "100px", slot: "actions" },
];

// --- Data fetching ---
async function fetchEquipment(): Promise<void> {
  loading.value = true;
  error.value = null;
  try {
    const params: Record<string, unknown> = {
      page: currentPage.value,
      page_size: pageSize.value,
    };
    if (searchQuery.value) params.search = searchQuery.value;
    if (activeFilters.value.criticality) params.criticality = activeFilters.value.criticality;
    if (activeFilters.value.active !== undefined) params.active = activeFilters.value.active;

    const data = await equipmentApi.list(params);
    equipmentList.value = data.results ?? [];
    totalCount.value = data.count ?? 0;
  } catch (err: any) {
    error.value = err.response?.data?.detail ?? "Failed to load equipment";
  } finally {
    loading.value = false;
  }
}

async function loadReferenceData(): Promise<void> {
  try {
    const [systemsData, discData] = await Promise.all([
      systemsApi.list({ page_size: 100 }).catch(() => ({ results: [] as TurbineSystem[] })),
      disciplinesApi.list().catch(() => [] as Discipline[]),
    ]);
    systems.value = (systemsData as any).results ?? (systemsData as any) ?? [];
    disciplines.value = discData as Discipline[];
  } catch { /* silent */ }
}

// --- Handlers ---
function handleSearch(q: string) {
  searchQuery.value = q;
  currentPage.value = 1;
  fetchEquipment();
}

function handleFilterApply() {
  currentPage.value = 1;
  fetchEquipment();
}

function handleFilterReset() {
  activeFilters.value = {};
  currentPage.value = 1;
  fetchEquipment();
}

function handlePageChange(page: number) {
  currentPage.value = page;
  fetchEquipment();
}

function handleRowClick(row: Record<string, unknown>) {
  router.push({ name: "equipment-detail", params: { id: String(row.id) } });
}

function resetForm() {
  Object.assign(formData, {
    system: "",
    parent_equipment: null,
    equipment_tag: "",
    name: "",
    equipment_type: "",
    manufacturer: "",
    model: "",
    serial_number: "",
    quantity_installed: 1,
    quantity_required: 1,
    standby_quantity: 0,
    redundancy_enabled: false,
    criticality: 3,
    shutdown_impact: "no_immediate_impact",
    description: "",
    active: true,
  });
  formErrors.value = {};
}

function openCreateModal() {
  resetForm();
  showCreateModal.value = true;
}

function openEditModal(row: Record<string, unknown>) {
  selectedEquipment.value = row as unknown as EquipmentListItem;
  equipmentApi.get(row.id as string).then((eq) => {
    Object.assign(formData, {
      system: eq.system,
      parent_equipment: eq.parent_equipment,
      equipment_tag: eq.equipment_tag,
      name: eq.name,
      equipment_type: eq.equipment_type,
      manufacturer: eq.manufacturer,
      model: eq.model,
      serial_number: eq.serial_number,
      quantity_installed: eq.quantity_installed,
      quantity_required: eq.quantity_required,
      standby_quantity: eq.standby_quantity,
      redundancy_enabled: eq.redundancy_enabled,
      criticality: eq.criticality,
      shutdown_impact: eq.shutdown_impact,
      description: eq.description,
      active: eq.active,
    });
    showEditModal.value = true;
  });
}

async function handleCreate() {
  formLoading.value = true;
  formErrors.value = {};
  try {
    await equipmentApi.create(formData);
    showCreateModal.value = false;
    fetchEquipment();
  } catch (err: any) {
    formErrors.value = err.response?.data?.errors ?? {};
  } finally {
    formLoading.value = false;
  }
}

async function handleUpdate() {
  if (!selectedEquipment.value) return;
  formLoading.value = true;
  formErrors.value = {};
  try {
    await equipmentApi.update(selectedEquipment.value.id, formData);
    showEditModal.value = false;
    fetchEquipment();
  } catch (err: any) {
    formErrors.value = err.response?.data?.errors ?? {};
  } finally {
    formLoading.value = false;
  }
}

function openDeleteConfirm(row: Record<string, unknown>) {
  selectedEquipment.value = row as unknown as EquipmentListItem;
  showDeleteConfirm.value = true;
}

async function handleDelete() {
  if (!selectedEquipment.value) return;
  try {
    await equipmentApi.delete(selectedEquipment.value.id);
    showDeleteConfirm.value = false;
    selectedEquipment.value = null;
    fetchEquipment();
  } catch { /* silent */ }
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
onMounted(() => {
  fetchEquipment();
  loadReferenceData();
});
</script>

<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="text-2xl font-bold text-[var(--color-foreground)]">Equipment</h1>
        <p class="text-sm text-[var(--color-muted)]">Manage equipment within turbine systems</p>
      </div>
      <button class="btn-primary" @click="openCreateModal">
        <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
        </svg>
        Add Equipment
      </button>
    </div>

    <!-- Search & Filters -->
    <div class="space-y-4">
      <SearchBar v-model="searchQuery" placeholder="Search equipment by tag, name, manufacturer…" @search="handleSearch" />
      <FilterPanel v-model="activeFilters" :filters="filters" @apply="handleFilterApply" @reset="handleFilterReset" />
    </div>

    <!-- Loading / Error / Empty -->
    <LoadingState v-if="loading" message="Loading equipment…" />
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchEquipment" />
    <EmptyState v-else-if="equipmentList.length === 0" icon="⚙️" title="No equipment found" message="Add equipment to your turbine systems to get started." />

    <!-- Table -->
    <template v-else>
      <div class="card overflow-hidden p-0">
        <DataTable :columns="columns" :rows="equipmentList" :loading="false" row-key="id" @row-click="handleRowClick">
          <template #criticality="{ row }">
            <span :class="[criticalityClass((row as EquipmentListItem).criticality), 'rounded px-1.5 py-0.5 text-[10px] font-bold']">
              {{ criticalityLabel((row as EquipmentListItem).criticality) }}
            </span>
          </template>
          <template #active="{ row }">
            <StatusBadge :status="(row as EquipmentListItem).active ? 'active' : 'inactive'" />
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
    <Modal :open="showCreateModal" title="Add Equipment" max-width="max-w-2xl" @close="showCreateModal = false">
      <form class="space-y-4" @submit.prevent="handleCreate">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div class="form-group">
            <label class="label">System *</label>
            <select v-model="formData.system" class="select" required>
              <option value="">Select system…</option>
              <option v-for="s in systems" :key="s.id" :value="s.id">{{ s.turbine_tag }} — {{ s.name }}</option>
            </select>
            <p v-if="formErrors.system" class="text-xs text-red-500">{{ formErrors.system[0] }}</p>
          </div>
          <div class="form-group">
            <label class="label">Equipment Tag *</label>
            <input v-model="formData.equipment_tag" class="input" placeholder="e.g. P-101" required />
            <p v-if="formErrors.equipment_tag" class="text-xs text-red-500">{{ formErrors.equipment_tag[0] }}</p>
          </div>
          <div class="form-group">
            <label class="label">Name *</label>
            <input v-model="formData.name" class="input" placeholder="e.g. Main Oil Pump" required />
          </div>
          <div class="form-group">
            <label class="label">Type</label>
            <input v-model="formData.equipment_type" class="input" placeholder="e.g. Pump, Compressor, Valve" />
          </div>
          <div class="form-group">
            <label class="label">Manufacturer</label>
            <input v-model="formData.manufacturer" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Model</label>
            <input v-model="formData.model" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Serial Number</label>
            <input v-model="formData.serial_number" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Criticality</label>
            <select v-model="formData.criticality" class="select">
              <option :value="1">Critical</option>
              <option :value="2">High</option>
              <option :value="3">Medium</option>
              <option :value="4">Low</option>
            </select>
          </div>
          <div class="form-group">
            <label class="label">Quantity Installed</label>
            <input v-model.number="formData.quantity_installed" type="number" min="1" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Quantity Required</label>
            <input v-model.number="formData.quantity_required" type="number" min="1" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Standby Quantity</label>
            <input v-model.number="formData.standby_quantity" type="number" min="0" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Shutdown Impact</label>
            <select v-model="formData.shutdown_impact" class="select">
              <option value="no_immediate_impact">No Immediate Impact</option>
              <option value="production_reduction">Production Reduction</option>
              <option value="shutdown_within_hours">Shutdown Within Hours</option>
              <option value="immediate_shutdown">Immediate Shutdown</option>
              <option value="safety_critical">Safety Critical</option>
              <option value="environmental_critical">Environmental Critical</option>
            </select>
          </div>
        </div>
        <div class="form-group">
          <label class="label">Description</label>
          <textarea v-model="formData.description" rows="2" class="input" />
        </div>
        <div class="flex justify-end gap-3 border-t border-[var(--color-border)] pt-4">
          <button type="button" class="btn-secondary" @click="showCreateModal = false">Cancel</button>
          <button type="submit" class="btn-primary" :disabled="formLoading">
            {{ formLoading ? "Creating…" : "Add Equipment" }}
          </button>
        </div>
      </form>
    </Modal>

    <!-- Edit Modal -->
    <Modal :open="showEditModal" title="Edit Equipment" max-width="max-w-2xl" @close="showEditModal = false">
      <form class="space-y-4" @submit.prevent="handleUpdate">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div class="form-group">
            <label class="label">Equipment Tag *</label>
            <input v-model="formData.equipment_tag" class="input" required />
          </div>
          <div class="form-group">
            <label class="label">Name *</label>
            <input v-model="formData.name" class="input" required />
          </div>
          <div class="form-group">
            <label class="label">Type</label>
            <input v-model="formData.equipment_type" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Manufacturer</label>
            <input v-model="formData.manufacturer" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Model</label>
            <input v-model="formData.model" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Criticality</label>
            <select v-model="formData.criticality" class="select">
              <option :value="1">Critical</option>
              <option :value="2">High</option>
              <option :value="3">Medium</option>
              <option :value="4">Low</option>
            </select>
          </div>
          <div class="form-group">
            <label class="label">Quantity Installed</label>
            <input v-model.number="formData.quantity_installed" type="number" min="1" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Quantity Required</label>
            <input v-model.number="formData.quantity_required" type="number" min="1" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Standby Quantity</label>
            <input v-model.number="formData.standby_quantity" type="number" min="0" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Shutdown Impact</label>
            <select v-model="formData.shutdown_impact" class="select">
              <option value="no_immediate_impact">No Immediate Impact</option>
              <option value="production_reduction">Production Reduction</option>
              <option value="shutdown_within_hours">Shutdown Within Hours</option>
              <option value="immediate_shutdown">Immediate Shutdown</option>
              <option value="safety_critical">Safety Critical</option>
              <option value="environmental_critical">Environmental Critical</option>
            </select>
          </div>
        </div>
        <div class="form-group">
          <label class="label">Description</label>
          <textarea v-model="formData.description" rows="2" class="input" />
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
      title="Delete Equipment"
      :message="`Are you sure you want to delete equipment ${selectedEquipment?.equipment_tag ?? ''}?`"
      confirm-text="Delete"
      variant="danger"
      @confirm="handleDelete"
      @cancel="showDeleteConfirm = false"
    />
  </div>
</template>
