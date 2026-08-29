<script setup lang="ts">
/**
 * EquipmentDetailView
 *
 * Professional equipment detail page with tabbed navigation:
 * Overview | Components
 *
 * Shows full equipment data, parent/child relationships,
 * and component management.
 */
import { ref, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { equipmentApi, componentsApi } from "@/services/turbines";
import { LoadingState, ErrorState, StatusBadge, Modal, ConfirmDialog } from "@/components/ui";
import type { Equipment, EquipmentComponent, ComponentFormData } from "@/types/turbines";

const route = useRoute();
const router = useRouter();
const equipmentId = computed(() => route.params.id as string);

// --- Data ---
const equipment = ref<Equipment | null>(null);
const loading = ref(true);
const error = ref<string | null>(null);

// --- Tab state ---
const activeTab = ref<"overview" | "components">("overview");

// --- Modal state ---
const showComponentModal = ref(false);
const showDeleteConfirm = ref(false);
const selectedComponent = ref<EquipmentComponent | null>(null);
const componentFormLoading = ref(false);
const componentFormErrors = ref<Record<string, string[]>>({});
const isEdit = ref(false);

const componentForm = ref<ComponentFormData>({
  equipment: "",
  component_number: "",
  name: "",
  component_type: "",
  manufacturer: "",
  model: "",
  serial_number: "",
  quantity_installed: 1,
  quantity_required: 1,
  criticality: 3,
  shutdown_impact: "no_immediate_impact",
  repairable: true,
  description: "",
  active: true,
});

// --- Computed ---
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

function shutdownImpactLabel(impact: string): string {
  const map: Record<string, string> = {
    immediate_shutdown: "Immediate Shutdown",
    shutdown_within_hours: "Shutdown Within Hours",
    production_reduction: "Production Reduction",
    no_immediate_impact: "No Immediate Impact",
    safety_critical: "Safety Critical",
    environmental_critical: "Environmental Critical",
  };
  return map[impact] ?? impact;
}

function shutdownImpactClass(impact: string): string {
  if (impact === "immediate_shutdown" || impact === "safety_critical") return "text-red-600 dark:text-red-400";
  if (impact === "shutdown_within_hours") return "text-orange-600 dark:text-orange-400";
  if (impact === "production_reduction") return "text-yellow-600 dark:text-yellow-400";
  return "text-green-600 dark:text-green-400";
}

// --- Data fetching ---
async function fetchEquipment(): Promise<void> {
  loading.value = true;
  error.value = null;
  try {
    equipment.value = await equipmentApi.get(equipmentId.value);
  } catch (err: any) {
    error.value = err.response?.data?.detail ?? "Failed to load equipment";
  } finally {
    loading.value = false;
  }
}

// --- Component CRUD ---
function resetComponentForm() {
  componentForm.value = {
    equipment: equipmentId.value,
    component_number: "",
    name: "",
    component_type: "",
    manufacturer: "",
    model: "",
    serial_number: "",
    quantity_installed: 1,
    quantity_required: 1,
    criticality: 3,
    shutdown_impact: "no_immediate_impact",
    repairable: true,
    description: "",
    active: true,
  };
  componentFormErrors.value = {};
}

function openCreateComponent() {
  isEdit.value = false;
  resetComponentForm();
  componentForm.value.equipment = equipmentId.value;
  showComponentModal.value = true;
}

function openEditComponent(comp: EquipmentComponent) {
  isEdit.value = true;
  componentForm.value = {
    equipment: comp.equipment,
    component_number: comp.component_number,
    name: comp.name,
    component_type: comp.component_type,
    manufacturer: comp.manufacturer,
    model: comp.model,
    serial_number: comp.serial_number,
    quantity_installed: comp.quantity_installed,
    quantity_required: comp.quantity_required,
    criticality: comp.criticality,
    shutdown_impact: comp.shutdown_impact,
    repairable: comp.repairable,
    description: comp.description,
    active: comp.active,
  };
  selectedComponent.value = comp;
  showComponentModal.value = true;
}

async function handleSaveComponent() {
  componentFormLoading.value = true;
  componentFormErrors.value = {};
  try {
    if (isEdit.value && selectedComponent.value) {
      await componentsApi.update(selectedComponent.value.id, componentForm.value);
    } else {
      await componentsApi.create(componentForm.value);
    }
    showComponentModal.value = false;
    fetchEquipment();
  } catch (err: any) {
    componentFormErrors.value = err.response?.data?.errors ?? {};
  } finally {
    componentFormLoading.value = false;
  }
}

function openDeleteComponent(comp: EquipmentComponent) {
  selectedComponent.value = comp;
  showDeleteConfirm.value = true;
}

async function handleDeleteComponent() {
  if (!selectedComponent.value) return;
  try {
    await componentsApi.delete(selectedComponent.value.id);
    showDeleteConfirm.value = false;
    selectedComponent.value = null;
    fetchEquipment();
  } catch { /* silent */ }
}

// --- Lifecycle ---
onMounted(fetchEquipment);
</script>

<template>
  <div class="space-y-6">
    <!-- Loading -->
    <LoadingState v-if="loading" message="Loading equipment…" full-screen />

    <!-- Error -->
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchEquipment" />

    <template v-else-if="equipment">
      <!-- Breadcrumb nav -->
      <div class="flex items-center gap-2 text-sm text-[var(--color-muted)]">
        <router-link to="/equipment" class="hover:text-primary-600">Equipment</router-link>
        <span>/</span>
        <span class="text-[var(--color-foreground)] font-medium">{{ equipment.equipment_tag }}</span>
      </div>

      <!-- Header -->
      <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div class="flex items-center gap-4">
          <div class="flex h-14 w-14 items-center justify-center rounded-xl bg-blue-100 text-2xl dark:bg-blue-900/30">
            ⚙️
          </div>
          <div>
            <div class="flex items-center gap-3">
              <h1 class="text-2xl font-bold text-[var(--color-foreground)]">{{ equipment.equipment_tag }}</h1>
              <StatusBadge :status="equipment.active ? 'active' : 'inactive'" size="md" />
              <span :class="[criticalityClass(equipment.criticality), 'rounded px-2 py-0.5 text-xs font-bold']">
                {{ criticalityLabel(equipment.criticality) }}
              </span>
            </div>
            <p class="text-sm text-[var(--color-muted)]">
              {{ equipment.name }} — {{ equipment.system_name }}
              <span v-if="equipment.turbine_tag" class="ml-1 text-[var(--color-muted)]">({{ equipment.turbine_tag }})</span>
            </p>
          </div>
        </div>
        <div class="flex gap-2">
          <button class="btn-secondary" @click="router.back()">← Back</button>
        </div>
      </div>

      <!-- Tabs -->
      <div class="border-b border-[var(--color-border)]">
        <nav class="flex gap-0 -mb-px">
          <button
            v-for="tab in [{ key: 'overview' as const, label: 'Overview', icon: '📋' }, { key: 'components' as const, label: `Components (${equipment.components.length})`, icon: '🔩' }]"
            :key="tab.key"
            :class="[
              'flex items-center gap-2 border-b-2 px-4 py-3 text-sm font-medium transition-colors',
              activeTab === tab.key
                ? 'border-primary-600 text-primary-600 dark:text-primary-400'
                : 'border-transparent text-[var(--color-muted)] hover:border-gray-300 hover:text-[var(--color-foreground)]',
            ]"
            @click="activeTab = tab.key"
          >
            <span>{{ tab.icon }}</span>
            {{ tab.label }}
          </button>
        </nav>
      </div>

      <!-- ===== OVERVIEW ===== -->
      <div v-if="activeTab === 'overview'" class="space-y-6">
        <div class="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <!-- Basic Info -->
          <div class="card">
            <h3 class="card-title mb-4">Equipment Information</h3>
            <dl class="space-y-3 text-sm">
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Tag</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ equipment.equipment_tag }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Name</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ equipment.name }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Type</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ equipment.equipment_type || "—" }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Manufacturer</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ equipment.manufacturer || "—" }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Model</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ equipment.model || "—" }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Serial Number</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ equipment.serial_number || "—" }}</dd>
              </div>
              <div v-if="equipment.parent_tag" class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Parent Equipment</dt>
                <dd class="font-medium text-primary-600">{{ equipment.parent_tag }}</dd>
              </div>
            </dl>
          </div>

          <!-- Quantities & Redundancy -->
          <div class="card">
            <h3 class="card-title mb-4">Quantities & Redundancy</h3>
            <dl class="space-y-3 text-sm">
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Quantity Installed</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ equipment.quantity_installed }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Quantity Required</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ equipment.quantity_required }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Standby Quantity</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ equipment.standby_quantity }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Redundancy</dt>
                <dd>
                  <StatusBadge :status="equipment.redundancy_enabled ? 'active' : 'inactive'" />
                </dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Standby Ratio</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ (equipment.standby_ratio * 100).toFixed(1) }}%</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Shutdown Impact</dt>
                <dd :class="['font-medium', shutdownImpactClass(equipment.shutdown_impact)]">
                  {{ shutdownImpactLabel(equipment.shutdown_impact) }}
                </dd>
              </div>
            </dl>
          </div>
        </div>

        <!-- Description -->
        <div v-if="equipment.description" class="card">
          <h3 class="card-title mb-2">Description</h3>
          <p class="text-sm text-[var(--color-muted)]">{{ equipment.description }}</p>
        </div>

        <!-- Quick Stats -->
        <div class="grid grid-cols-2 gap-4 sm:grid-cols-4">
          <div class="kpi-card">
            <p class="kpi-label">Components</p>
            <p class="kpi-value text-2xl">{{ equipment.component_count }}</p>
          </div>
          <div class="kpi-card">
            <p class="kpi-label">Child Equipment</p>
            <p class="kpi-value text-2xl">{{ equipment.child_equipment_count }}</p>
          </div>
          <div class="kpi-card">
            <p class="kpi-label">Installed</p>
            <p class="kpi-value text-2xl">{{ equipment.quantity_installed }}</p>
          </div>
          <div class="kpi-card">
            <p class="kpi-label">Standby</p>
            <p class="kpi-value text-2xl">{{ equipment.standby_quantity }}</p>
          </div>
        </div>
      </div>

      <!-- ===== COMPONENTS ===== -->
      <div v-if="activeTab === 'components'" class="space-y-4">
        <div class="flex items-center justify-between">
          <h3 class="text-lg font-semibold text-[var(--color-foreground)]">Components</h3>
          <button class="btn-primary btn-sm" @click="openCreateComponent">+ Add Component</button>
        </div>

        <div v-if="equipment.components.length === 0" class="card text-center py-8">
          <p class="text-sm text-[var(--color-muted)]">No components defined for this equipment yet.</p>
        </div>

        <div v-else class="card overflow-hidden p-0">
          <table class="data-table">
            <thead>
              <tr>
                <th>Component #</th>
                <th>Name</th>
                <th>Type</th>
                <th>Manufacturer</th>
                <th class="text-center">Criticality</th>
                <th class="text-center">Installed</th>
                <th class="text-center">Required</th>
                <th class="text-center">Repairable</th>
                <th class="text-center">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="comp in equipment.components" :key="comp.id">
                <td class="font-medium text-[var(--color-foreground)]">{{ comp.component_number }}</td>
                <td>{{ comp.name }}</td>
                <td class="text-xs text-[var(--color-muted)]">{{ comp.component_type || "—" }}</td>
                <td class="text-xs text-[var(--color-muted)]">{{ comp.manufacturer || "—" }}</td>
                <td class="text-center">
                  <span :class="[criticalityClass(comp.criticality), 'rounded px-1.5 py-0.5 text-[10px] font-bold']">
                    {{ criticalityLabel(comp.criticality) }}
                  </span>
                </td>
                <td class="text-center text-sm">{{ comp.quantity_installed }}</td>
                <td class="text-center text-sm">{{ comp.quantity_required }}</td>
                <td class="text-center">
                  <StatusBadge :status="comp.repairable ? 'active' : 'inactive'" />
                </td>
                <td class="text-center">
                  <div class="flex items-center justify-center gap-1">
                    <button class="btn-ghost btn-sm" @click.stop="openEditComponent(comp)">Edit</button>
                    <button class="btn-ghost btn-sm text-red-500" @click.stop="openDeleteComponent(comp)">Delete</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>

    <!-- Component Create/Edit Modal -->
    <Modal :open="showComponentModal" :title="isEdit ? 'Edit Component' : 'Add Component'" max-width="max-w-2xl" @close="showComponentModal = false">
      <form class="space-y-4" @submit.prevent="handleSaveComponent">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div class="form-group">
            <label class="label">Component Number *</label>
            <input v-model="componentForm.component_number" class="input" placeholder="e.g. BRG-001" required />
          </div>
          <div class="form-group">
            <label class="label">Name *</label>
            <input v-model="componentForm.name" class="input" placeholder="e.g. Main Bearing" required />
          </div>
          <div class="form-group">
            <label class="label">Type</label>
            <input v-model="componentForm.component_type" class="input" placeholder="e.g. Bearing, Seal, Shaft" />
          </div>
          <div class="form-group">
            <label class="label">Manufacturer</label>
            <input v-model="componentForm.manufacturer" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Criticality</label>
            <select v-model="componentForm.criticality" class="select">
              <option :value="1">Critical</option>
              <option :value="2">High</option>
              <option :value="3">Medium</option>
              <option :value="4">Low</option>
            </select>
          </div>
          <div class="form-group">
            <label class="label">Shutdown Impact</label>
            <select v-model="componentForm.shutdown_impact" class="select">
              <option value="no_immediate_impact">No Immediate Impact</option>
              <option value="production_reduction">Production Reduction</option>
              <option value="shutdown_within_hours">Shutdown Within Hours</option>
              <option value="immediate_shutdown">Immediate Shutdown</option>
              <option value="safety_critical">Safety Critical</option>
              <option value="environmental_critical">Environmental Critical</option>
            </select>
          </div>
          <div class="form-group">
            <label class="label">Quantity Installed</label>
            <input v-model.number="componentForm.quantity_installed" type="number" min="1" class="input" />
          </div>
          <div class="form-group">
            <label class="label">Quantity Required</label>
            <input v-model.number="componentForm.quantity_required" type="number" min="1" class="input" />
          </div>
        </div>
        <div class="form-group">
          <label class="label">Description</label>
          <textarea v-model="componentForm.description" rows="2" class="input" />
        </div>
        <div class="flex justify-end gap-3 border-t border-[var(--color-border)] pt-4">
          <button type="button" class="btn-secondary" @click="showComponentModal = false">Cancel</button>
          <button type="submit" class="btn-primary" :disabled="componentFormLoading">
            {{ componentFormLoading ? "Saving…" : (isEdit ? "Update" : "Add Component") }}
          </button>
        </div>
      </form>
    </Modal>

    <!-- Delete Component Confirm -->
    <ConfirmDialog
      :open="showDeleteConfirm"
      title="Delete Component"
      :message="`Are you sure you want to delete component ${selectedComponent?.component_number ?? ''}?`"
      confirm-text="Delete"
      variant="danger"
      @confirm="handleDeleteComponent"
      @cancel="showDeleteConfirm = false"
    />
  </div>
</template>
