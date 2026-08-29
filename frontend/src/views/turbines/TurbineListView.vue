<script setup lang="ts">
/**
 * TurbineListView
 *
 * Displays a filterable, searchable, sortable data table of all turbines
 * with quick-create and quick-edit modals.
 */
import { ref, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import { turbinesApi } from "@/services/turbines";
import { DataTable, SearchBar, FilterPanel, Pagination, Modal, StatusBadge, LoadingState, ErrorState, EmptyState, ConfirmDialog } from "@/components/ui";
import type { Column } from "@/components/ui/DataTable.vue";
import type { FilterConfig } from "@/types";
import type { TurbineListItem, TurbineFormData } from "@/types/turbines";

const router = useRouter();

// --- State ---
const turbines = ref<TurbineListItem[]>([]);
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
const selectedTurbine = ref<TurbineListItem | null>(null);
const formLoading = ref(false);
const formErrors = ref<Record<string, string[]>>({});

const formData = reactive<TurbineFormData>({
  tag_number: "",
  name: "",
  manufacturer: "",
  model: "",
  serial_number: "",
  turbine_type: "gas",
  rated_power: null,
  rated_speed: null,
  installation_location: "",
  commissioning_date: null,
  operating_hours: 0,
  operating_cycles: 0,
  description: "",
  status: "active",
});

// --- Filters ---
const filters: FilterConfig[] = [
  {
    key: "status",
    label: "Status",
    type: "select",
    options: [
      { value: "active", label: "Active" },
      { value: "inactive", label: "Inactive" },
      { value: "maintenance", label: "Maintenance" },
      { value: "decommissioned", label: "Decommissioned" },
    ],
  },
  {
    key: "turbine_type",
    label: "Type",
    type: "select",
    options: [
      { value: "gas", label: "Gas Turbine" },
      { value: "steam", label: "Steam Turbine" },
      { value: "hydro", label: "Hydro Turbine" },
      { value: "wind", label: "Wind Turbine" },
      { value: "other", label: "Other" },
    ],
  },
  {
    key: "manufacturer",
    label: "Manufacturer",
    type: "text",
    placeholder: "Filter by manufacturer…",
  },
];

// --- Table columns ---
const columns: Column[] = [
  { key: "tag_number", label: "Tag", sortable: true, width: "120px" },
  { key: "name", label: "Name", sortable: true },
  { key: "manufacturer", label: "Manufacturer", sortable: true },
  { key: "model", label: "Model" },
  { key: "turbine_type", label: "Type", sortable: true, align: "center" },
  { key: "status", label: "Status", sortable: true, align: "center", slot: "status" },
  { key: "system_count", label: "Systems", align: "center" },
  { key: "operating_hours", label: "Hours", sortable: true, align: "right" },
  { key: "_actions", label: "", align: "center", width: "100px", slot: "actions" },
];

// --- Data fetching ---
async function fetchTurbines(): Promise<void> {
  loading.value = true;
  error.value = null;
  try {
    const params: Record<string, unknown> = {
      page: currentPage.value,
      page_size: pageSize.value,
    };
    if (searchQuery.value) params.search = searchQuery.value;
    if (activeFilters.value.status) params.status = activeFilters.value.status;
    if (activeFilters.value.turbine_type) params.turbine_type = activeFilters.value.turbine_type;
    if (activeFilters.value.manufacturer) params.manufacturer = activeFilters.value.manufacturer;

    const data = await turbinesApi.list(params);
    turbines.value = data.results ?? [];
    totalCount.value = data.count ?? 0;
  } catch (err: any) {
    error.value = err.response?.data?.detail ?? "Failed to load turbines";
  } finally {
    loading.value = false;
  }
}

// --- Handlers ---
function handleSearch(q: string) {
  searchQuery.value = q;
  currentPage.value = 1;
  fetchTurbines();
}

function handleFilterApply() {
  currentPage.value = 1;
  fetchTurbines();
}

function handleFilterReset() {
  activeFilters.value = {};
  currentPage.value = 1;
  fetchTurbines();
}

function handlePageChange(page: number) {
  currentPage.value = page;
  fetchTurbines();
}

function handleRowClick(row: Record<string, unknown>) {
  router.push({ name: "turbine-detail", params: { id: String(row.id) } });
}

function resetForm() {
  Object.assign(formData, {
    tag_number: "",
    name: "",
    manufacturer: "",
    model: "",
    serial_number: "",
    turbine_type: "gas",
    rated_power: null,
    rated_speed: null,
    installation_location: "",
    commissioning_date: null,
    operating_hours: 0,
    operating_cycles: 0,
    description: "",
    status: "active",
  });
  formErrors.value = {};
}

function openCreateModal() {
  resetForm();
  showCreateModal.value = true;
}

function openEditModal(row: Record<string, unknown>) {
  selectedTurbine.value = row as unknown as TurbineListItem;
  turbinesApi.get(row.id as string).then((turbine) => {
    Object.assign(formData, {
      tag_number: turbine.tag_number,
      name: turbine.name,
      manufacturer: turbine.manufacturer,
      model: turbine.model,
      serial_number: turbine.serial_number,
      turbine_type: turbine.turbine_type,
      rated_power: turbine.rated_power,
      rated_speed: turbine.rated_speed,
      installation_location: turbine.installation_location,
      commissioning_date: turbine.commissioning_date,
      operating_hours: turbine.operating_hours,
      operating_cycles: turbine.operating_cycles,
      description: turbine.description,
      status: turbine.status,
    });
    showEditModal.value = true;
  });
}

async function handleCreate() {
  formLoading.value = true;
  formErrors.value = {};
  try {
    await turbinesApi.create(formData);
    showCreateModal.value = false;
    fetchTurbines();
  } catch (err: any) {
    formErrors.value = err.response?.data?.errors ?? {};
  } finally {
    formLoading.value = false;
  }
}

async function handleUpdate() {
  if (!selectedTurbine.value) return;
  formLoading.value = true;
  formErrors.value = {};
  try {
    await turbinesApi.update(selectedTurbine.value.id, formData);
    showEditModal.value = false;
    fetchTurbines();
  } catch (err: any) {
    formErrors.value = err.response?.data?.errors ?? {};
  } finally {
    formLoading.value = false;
  }
}

function openDeleteConfirm(row: Record<string, unknown>) {
  selectedTurbine.value = row as unknown as TurbineListItem;
  showDeleteConfirm.value = true;
}

async function handleDelete() {
  if (!selectedTurbine.value) return;
  try {
    await turbinesApi.delete(selectedTurbine.value.id);
    showDeleteConfirm.value = false;
    selectedTurbine.value = null;
    fetchTurbines();
  } catch {
    // error handled silently
  }
}

// --- Lifecycle ---
onMounted(fetchTurbines);
</script>

<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="text-2xl font-bold text-[var(--color-foreground)]">Turbines</h1>
        <p class="text-sm text-[var(--color-muted)]">Manage turbine fleet assets and hierarchy</p>
      </div>
      <button class="btn-primary" @click="openCreateModal">
        <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
        </svg>
        Add Turbine
      </button>
    </div>

    <!-- Search & Filters -->
    <div class="space-y-4">
      <SearchBar v-model="searchQuery" placeholder="Search turbines by tag, name, manufacturer…" @search="handleSearch" />
      <FilterPanel v-model="activeFilters" :filters="filters" @apply="handleFilterApply" @reset="handleFilterReset" />
    </div>

    <!-- Loading -->
    <LoadingState v-if="loading" message="Loading turbines…" />

    <!-- Error -->
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchTurbines" />

    <!-- Empty -->
    <EmptyState v-else-if="turbines.length === 0" icon="🌀" title="No turbines found" message="Create your first turbine to get started." />

    <!-- Table -->
    <template v-else>
      <div class="card overflow-hidden p-0">
        <DataTable :columns="columns" :rows="turbines" :loading="false" row-key="id" @row-click="handleRowClick">
          <template #status="{ row }">
            <StatusBadge :status="(row as TurbineListItem).status" />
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
    <Modal :open="showCreateModal" title="Create Turbine" max-width="max-w-2xl" @close="showCreateModal = false">
      <form class="space-y-4" @submit.prevent="handleCreate">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div class="form-group">
            <label class="label">Tag Number *</label>
            <input v-model="formData.tag_number" class="input" placeholder="e.g. GT-101" required />
            <p v-if="formErrors.tag_number" class="text-xs text-red-500">{{ formErrors.tag_number[0] }}</p>
          </div>
          <div class="form-group">
            <label class="label">Name *</label>
            <input v-model="formData.name" class="input" placeholder="e.g. Gas Turbine Unit 1" required />
            <p v-if="formErrors.name" class="text-xs text-red-500">{{ formErrors.name[0] }}</p>
          </div>
          <div class="form-group">
            <label class="label">Serial Number *</label>
            <input v-model="formData.serial_number" class="input" placeholder="e.g. SN-2024-001" required />
            <p v-if="formErrors.serial_number" class="text-xs text-red-500">{{ formErrors.serial_number[0] }}</p>
          </div>
          <div class="form-group">
            <label class="label">Type</label>
            <select v-model="formData.turbine_type" class="select">
              <option value="gas">Gas Turbine</option>
              <option value="steam">Steam Turbine</option>
              <option value="hydro">Hydro Turbine</option>
              <option value="wind">Wind Turbine</option>
              <option value="other">Other</option>
            </select>
          </div>
          <div class="form-group">
            <label class="label">Manufacturer</label>
            <input v-model="formData.manufacturer" class="input" placeholder="e.g. GE, Siemens" />
          </div>
          <div class="form-group">
            <label class="label">Model</label>
            <input v-model="formData.model" class="input" placeholder="e.g. 7FA.05" />
          </div>
          <div class="form-group">
            <label class="label">Rated Power (MW)</label>
            <input v-model.number="formData.rated_power" type="number" step="0.01" class="input" placeholder="e.g. 150" />
          </div>
          <div class="form-group">
            <label class="label">Rated Speed (RPM)</label>
            <input v-model.number="formData.rated_speed" type="number" step="0.01" class="input" placeholder="e.g. 3600" />
          </div>
          <div class="form-group">
            <label class="label">Status</label>
            <select v-model="formData.status" class="select">
              <option value="active">Active</option>
              <option value="inactive">Inactive</option>
              <option value="maintenance">Under Maintenance</option>
              <option value="decommissioned">Decommissioned</option>
            </select>
          </div>
          <div class="form-group">
            <label class="label">Commissioning Date</label>
            <input v-model="formData.commissioning_date" type="date" class="input" />
          </div>
        </div>
        <div class="form-group">
          <label class="label">Location</label>
          <input v-model="formData.installation_location" class="input" placeholder="e.g. Power Plant Unit 3" />
        </div>
        <div class="form-group">
          <label class="label">Description</label>
          <textarea v-model="formData.description" rows="2" class="input" placeholder="Optional description…" />
        </div>
        <div class="flex justify-end gap-3 border-t border-[var(--color-border)] pt-4">
          <button type="button" class="btn-secondary" @click="showCreateModal = false">Cancel</button>
          <button type="submit" class="btn-primary" :disabled="formLoading">
            {{ formLoading ? "Creating…" : "Create Turbine" }}
          </button>
        </div>
      </form>
    </Modal>

    <!-- Edit Modal -->
    <Modal :open="showEditModal" title="Edit Turbine" max-width="max-w-2xl" @close="showEditModal = false">
      <form class="space-y-4" @submit.prevent="handleUpdate">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div class="form-group">
            <label class="label">Tag Number *</label>
            <input v-model="formData.tag_number" class="input" required />
            <p v-if="formErrors.tag_number" class="text-xs text-red-500">{{ formErrors.tag_number[0] }}</p>
          </div>
          <div class="form-group">
            <label class="label">Name *</label>
            <input v-model="formData.name" class="input" required />
            <p v-if="formErrors.name" class="text-xs text-red-500">{{ formErrors.name[0] }}</p>
          </div>
          <div class="form-group">
            <label class="label">Serial Number *</label>
            <input v-model="formData.serial_number" class="input" required />
          </div>
          <div class="form-group">
            <label class="label">Type</label>
            <select v-model="formData.turbine_type" class="select">
              <option value="gas">Gas Turbine</option>
              <option value="steam">Steam Turbine</option>
              <option value="hydro">Hydro Turbine</option>
              <option value="wind">Wind Turbine</option>
              <option value="other">Other</option>
            </select>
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
            <label class="label">Rated Power (MW)</label>
            <input v-model.number="formData.rated_power" type="number" step="0.01" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Rated Speed (RPM)</label>
            <input v-model.number="formData.rated_speed" type="number" step="0.01" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Status</label>
            <select v-model="formData.status" class="select">
              <option value="active">Active</option>
              <option value="inactive">Inactive</option>
              <option value="maintenance">Under Maintenance</option>
              <option value="decommissioned">Decommissioned</option>
            </select>
          </div>
          <div class="form-group">
            <label class="label">Commissioning Date</label>
            <input v-model="formData.commissioning_date" type="date" class="input" />
          </div>
        </div>
        <div class="form-group">
          <label class="label">Location</label>
          <input v-model="formData.installation_location" class="input" />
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
      title="Delete Turbine"
      :message="`Are you sure you want to delete turbine ${selectedTurbine?.tag_number ?? ''}? This action cannot be undone.`"
      confirm-text="Delete"
      variant="danger"
      @confirm="handleDelete"
      @cancel="showDeleteConfirm = false"
    />
  </div>
</template>
