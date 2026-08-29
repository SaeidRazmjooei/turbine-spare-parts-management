<script setup lang="ts">
/**
 * TurbineDetailView
 *
 * Professional turbine detail page with tabbed navigation:
 * Overview | Systems | Equipment | Hierarchy
 *
 * All data comes from Django REST API.
 */
import { ref, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { turbinesApi, systemsApi } from "@/services/turbines";
import { LoadingState, ErrorState, StatusBadge, Modal, ConfirmDialog } from "@/components/ui";
import HierarchyTree from "@/components/HierarchyTree.vue";
import type { Turbine, TurbineSystem, TurbineHierarchy, EquipmentListItem, SystemFormData } from "@/types/turbines";

const route = useRoute();
const router = useRouter();
const turbineId = computed(() => route.params.id as string);

// --- Data ---
const turbine = ref<Turbine | null>(null);
const systems = ref<TurbineSystem[]>([]);
const hierarchy = ref<TurbineHierarchy | null>(null);
const allEquipment = ref<EquipmentListItem[]>([]);
const loading = ref(true);
const error = ref<string | null>(null);

// --- Tab state ---
const activeTab = ref<"overview" | "systems" | "equipment" | "hierarchy">("overview");

// --- Modal state ---
const showSystemModal = ref(false);
const showDeleteConfirm = ref(false);
const selectedSystem = ref<TurbineSystem | null>(null);
const systemFormLoading = ref(false);
const systemFormErrors = ref<Record<string, string[]>>({});

const systemForm = ref<SystemFormData>({
  turbine: "",
  discipline: null,
  name: "",
  tag_number: "",
  description: "",
  criticality: 3,
  active: true,
});

// --- Computed ---
const criticalityLabel = (level: number): string => {
  if (level === 1) return "Critical";
  if (level === 2) return "High";
  if (level === 3) return "Medium";
  return "Low";
};

const criticalityClass = (level: number): string => {
  if (level === 1) return "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300";
  if (level === 2) return "bg-orange-100 text-orange-700 dark:bg-orange-900/40 dark:text-orange-300";
  if (level === 3) return "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/40 dark:text-yellow-300";
  return "bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300";
};

const turbineTypeLabel = (type: string): string => {
  const map: Record<string, string> = { gas: "Gas Turbine", steam: "Steam Turbine", hydro: "Hydro Turbine", wind: "Wind Turbine", other: "Other" };
  return map[type] ?? type;
};

const tabs = [
  { key: "overview" as const, label: "Overview", icon: "📋" },
  { key: "systems" as const, label: "Systems", icon: "🔗" },
  { key: "equipment" as const, label: "Equipment", icon: "⚙️" },
  { key: "hierarchy" as const, label: "Hierarchy", icon: "🌳" },
];

// --- Data fetching ---
async function fetchAll(): Promise<void> {
  loading.value = true;
  error.value = null;
  try {
    const [turbineData, systemsData, hierarchyData] = await Promise.all([
      turbinesApi.get(turbineId.value),
      turbinesApi.systems(turbineId.value),
      turbinesApi.hierarchy(turbineId.value),
    ]);
    turbine.value = turbineData;
    systems.value = systemsData;
    hierarchy.value = hierarchyData;

    // Fetch equipment for all systems
    const equipPromises = systemsData.map((s: TurbineSystem) =>
      systemsApi.equipment(s.id).catch(() => [])
    );
    const equipResults = await Promise.all(equipPromises);
    allEquipment.value = equipResults.flat();
  } catch (err: any) {
    error.value = err.response?.data?.detail ?? "Failed to load turbine data";
  } finally {
    loading.value = false;
  }
}

// --- System CRUD ---
function openCreateSystem() {
  systemForm.value = {
    turbine: turbineId.value,
    discipline: null,
    name: "",
    tag_number: "",
    description: "",
    criticality: 3,
    active: true,
  };
  systemFormErrors.value = {};
  showSystemModal.value = true;
}

async function handleCreateSystem() {
  systemFormLoading.value = true;
  systemFormErrors.value = {};
  try {
    await systemsApi.create(systemForm.value);
    showSystemModal.value = false;
    fetchAll();
  } catch (err: any) {
    systemFormErrors.value = err.response?.data?.errors ?? {};
  } finally {
    systemFormLoading.value = false;
  }
}

function openDeleteSystem(system: TurbineSystem) {
  selectedSystem.value = system;
  showDeleteConfirm.value = true;
}

async function handleDeleteSystem() {
  if (!selectedSystem.value) return;
  try {
    await systemsApi.delete(selectedSystem.value.id);
    showDeleteConfirm.value = false;
    selectedSystem.value = null;
    fetchAll();
  } catch { /* silent */ }
}

function navigateToEquipment(id: string) {
  router.push({ name: "equipment-detail", params: { id } });
}

// --- Lifecycle ---
onMounted(fetchAll);
</script>

<template>
  <div class="space-y-6">
    <!-- Loading -->
    <LoadingState v-if="loading" message="Loading turbine data…" full-screen />

    <!-- Error -->
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchAll" />

    <template v-else-if="turbine">
      <!-- Breadcrumb nav -->
      <div class="flex items-center gap-2 text-sm text-[var(--color-muted)]">
        <router-link to="/turbines" class="hover:text-primary-600">Turbines</router-link>
        <span>/</span>
        <span class="text-[var(--color-foreground)] font-medium">{{ turbine.tag_number }}</span>
      </div>

      <!-- Header -->
      <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div class="flex items-center gap-4">
          <div class="flex h-14 w-14 items-center justify-center rounded-xl bg-primary-100 text-2xl dark:bg-primary-900/30">
            🌀
          </div>
          <div>
            <div class="flex items-center gap-3">
              <h1 class="text-2xl font-bold text-[var(--color-foreground)]">{{ turbine.tag_number }}</h1>
              <StatusBadge :status="turbine.status" size="md" />
            </div>
            <p class="text-sm text-[var(--color-muted)]">{{ turbine.name }} — {{ turbine.manufacturer || "No manufacturer" }}</p>
          </div>
        </div>
        <div class="flex gap-2">
          <button class="btn-secondary" @click="router.push('/turbines')">← Back</button>
        </div>
      </div>

      <!-- Tabs -->
      <div class="border-b border-[var(--color-border)]">
        <nav class="flex gap-0 -mb-px">
          <button
            v-for="tab in tabs"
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

      <!-- Tab content -->
      <!-- ===== OVERVIEW ===== -->
      <div v-if="activeTab === 'overview'" class="space-y-6">
        <div class="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <!-- Basic Info Card -->
          <div class="card">
            <h3 class="card-title mb-4">Basic Information</h3>
            <dl class="space-y-3 text-sm">
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Tag Number</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ turbine.tag_number }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Serial Number</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ turbine.serial_number }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Type</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ turbineTypeLabel(turbine.turbine_type) }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Manufacturer</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ turbine.manufacturer || "—" }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Model</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ turbine.model || "—" }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Location</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ turbine.installation_location || "—" }}</dd>
              </div>
              <div v-if="turbine.commissioning_date" class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Commissioned</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ turbine.commissioning_date }}</dd>
              </div>
            </dl>
          </div>

          <!-- Operating Data Card -->
          <div class="card">
            <h3 class="card-title mb-4">Operating Data</h3>
            <dl class="space-y-3 text-sm">
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Rated Power</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ turbine.rated_power ? `${turbine.rated_power} MW` : "—" }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Rated Speed</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ turbine.rated_speed ? `${turbine.rated_speed} RPM` : "—" }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Operating Hours</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ turbine.operating_hours?.toLocaleString() ?? "0" }} hrs</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Operating Cycles</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ turbine.operating_cycles?.toLocaleString() ?? "0" }}</dd>
              </div>
              <div class="flex justify-between">
                <dt class="text-[var(--color-muted)]">Systems</dt>
                <dd class="font-medium text-[var(--color-foreground)]">{{ turbine.system_count }}</dd>
              </div>
            </dl>
          </div>
        </div>

        <!-- Description -->
        <div v-if="turbine.description" class="card">
          <h3 class="card-title mb-2">Description</h3>
          <p class="text-sm text-[var(--color-muted)]">{{ turbine.description }}</p>
        </div>

        <!-- Quick stats -->
        <div class="grid grid-cols-2 gap-4 sm:grid-cols-4">
          <div class="kpi-card">
            <p class="kpi-label">Systems</p>
            <p class="kpi-value text-2xl">{{ turbine.system_count }}</p>
          </div>
          <div class="kpi-card">
            <p class="kpi-label">Equipment</p>
            <p class="kpi-value text-2xl">{{ allEquipment.length }}</p>
          </div>
          <div class="kpi-card">
            <p class="kpi-label">Operating Hours</p>
            <p class="kpi-value text-2xl">{{ turbine.operating_hours?.toLocaleString() ?? "0" }}</p>
          </div>
          <div class="kpi-card">
            <p class="kpi-label">Status</p>
            <div class="mt-1"><StatusBadge :status="turbine.status" size="md" /></div>
          </div>
        </div>
      </div>

      <!-- ===== SYSTEMS ===== -->
      <div v-if="activeTab === 'systems'" class="space-y-4">
        <div class="flex items-center justify-between">
          <h3 class="text-lg font-semibold text-[var(--color-foreground)]">Turbine Systems</h3>
          <button class="btn-primary btn-sm" @click="openCreateSystem">+ Add System</button>
        </div>

        <div v-if="systems.length === 0" class="card text-center py-8">
          <p class="text-sm text-[var(--color-muted)]">No systems defined for this turbine yet.</p>
        </div>

        <div v-else class="space-y-3">
          <div
            v-for="system in systems"
            :key="system.id"
            class="card flex items-center gap-4"
          >
            <div class="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-50 text-lg dark:bg-blue-900/30">
              🔗
            </div>
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-2">
                <span class="font-semibold text-[var(--color-foreground)]">{{ system.tag_number || system.name }}</span>
                <span :class="[criticalityClass(system.criticality), 'rounded px-1.5 py-0.5 text-[10px] font-bold']">
                  {{ criticalityLabel(system.criticality) }}
                </span>
                <span v-if="system.discipline_name" class="badge-info text-[10px]">{{ system.discipline_name }}</span>
              </div>
              <p class="text-xs text-[var(--color-muted)]">{{ system.name }} — {{ system.equipment_count }} equipment</p>
            </div>
            <button class="btn-ghost btn-sm text-red-500 hover:text-red-700" @click.stop="openDeleteSystem(system)">Delete</button>
          </div>
        </div>
      </div>

      <!-- ===== EQUIPMENT ===== -->
      <div v-if="activeTab === 'equipment'" class="space-y-4">
        <h3 class="text-lg font-semibold text-[var(--color-foreground)]">Equipment</h3>

        <div v-if="allEquipment.length === 0" class="card text-center py-8">
          <p class="text-sm text-[var(--color-muted)]">No equipment found. Add equipment to the turbine systems.</p>
        </div>

        <div v-else class="card overflow-hidden p-0">
          <table class="data-table">
            <thead>
              <tr>
                <th>Tag</th>
                <th>Name</th>
                <th>Type</th>
                <th>System</th>
                <th class="text-center">Criticality</th>
                <th class="text-center">Installed</th>
                <th class="text-center">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="eq in allEquipment"
                :key="eq.id"
                class="cursor-pointer"
                @click="navigateToEquipment(eq.id)"
              >
                <td class="font-medium text-[var(--color-foreground)]">{{ eq.equipment_tag }}</td>
                <td>{{ eq.name }}</td>
                <td class="text-xs text-[var(--color-muted)]">{{ eq.equipment_type || "—" }}</td>
                <td class="text-xs text-[var(--color-muted)]">{{ eq.system_name }}</td>
                <td class="text-center">
                  <span :class="[criticalityClass(eq.criticality), 'rounded px-1.5 py-0.5 text-[10px] font-bold']">
                    {{ criticalityLabel(eq.criticality) }}
                  </span>
                </td>
                <td class="text-center text-sm">{{ eq.quantity_installed }}</td>
                <td class="text-center">
                  <StatusBadge :status="eq.active ? 'active' : 'inactive'" />
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- ===== HIERARCHY ===== -->
      <div v-if="activeTab === 'hierarchy'" class="space-y-4">
        <h3 class="text-lg font-semibold text-[var(--color-foreground)]">Asset Hierarchy</h3>
        <div class="card">
          <HierarchyTree :hierarchy="hierarchy" :loading="false" @select-equipment="navigateToEquipment" />
        </div>
      </div>
    </template>

    <!-- Create System Modal -->
    <Modal :open="showSystemModal" title="Add System" max-width="max-w-lg" @close="showSystemModal = false">
      <form class="space-y-4" @submit.prevent="handleCreateSystem">
        <div class="form-group">
          <label class="label">System Name *</label>
          <input v-model="systemForm.name" class="input" placeholder="e.g. Lube Oil System" required />
          <p v-if="systemFormErrors.name" class="text-xs text-red-500">{{ systemFormErrors.name[0] }}</p>
        </div>
        <div class="grid grid-cols-2 gap-4">
          <div class="form-group">
            <label class="label">Tag Number</label>
            <input v-model="systemForm.tag_number" class="input" placeholder="e.g. SYS-LO-01" />
          </div>
          <div class="form-group">
            <label class="label">Criticality</label>
            <select v-model="systemForm.criticality" class="select">
              <option :value="1">Critical</option>
              <option :value="2">High</option>
              <option :value="3">Medium</option>
              <option :value="4">Low</option>
            </select>
          </div>
        </div>
        <div class="form-group">
          <label class="label">Description</label>
          <textarea v-model="systemForm.description" rows="2" class="input" />
        </div>
        <div class="flex justify-end gap-3 border-t border-[var(--color-border)] pt-4">
          <button type="button" class="btn-secondary" @click="showSystemModal = false">Cancel</button>
          <button type="submit" class="btn-primary" :disabled="systemFormLoading">
            {{ systemFormLoading ? "Creating…" : "Create System" }}
          </button>
        </div>
      </form>
    </Modal>

    <!-- Delete System Confirm -->
    <ConfirmDialog
      :open="showDeleteConfirm"
      title="Delete System"
      :message="`Are you sure you want to delete system ${selectedSystem?.name ?? ''}? All equipment in this system will be orphaned.`"
      confirm-text="Delete"
      variant="danger"
      @confirm="handleDeleteSystem"
      @cancel="showDeleteConfirm = false"
    />
  </div>
</template>
