<script setup lang="ts">
/**
 * SparePartDetailView
 *
 * Professional spare part detail page with tabs:
 * Overview | Inventory | Alternatives | Hierarchy
 *
 * Shows full spare part data, stock levels, alternatives, and asset trace.
 */
import { ref, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { sparePartsApi, inventoryApi } from "@/services/spare-parts";
import { LoadingState, ErrorState, StatusBadge, Modal } from "@/components/ui";
import type { SparePart, Inventory, SparePartAlternative, StockOperationInput, InventoryTransaction } from "@/types/spare-parts";

const route = useRoute();
const router = useRouter();
const partId = computed(() => route.params.id as string);

// --- Data ---
const part = ref<SparePart | null>(null);
const inventoryRecords = ref<Inventory[]>([]);
const alternatives = ref<SparePartAlternative[]>([]);
const transactions = ref<InventoryTransaction[]>([]);
const loading = ref(true);
const error = ref<string | null>(null);

// --- Tabs ---
const activeTab = ref<"overview" | "inventory" | "alternatives" | "hierarchy">("overview");

// --- Stock action modal ---
const showStockModal = ref(false);
const stockAction = ref<string>("");
const stockForm = ref<StockOperationInput>({ quantity: 0, reference_number: "", notes: "" });
const stockFormLoading = ref(false);
const stockFormError = ref<string | null>(null);
const selectedInventoryId = ref<string | null>(null);

const stockActionLabels: Record<string, string> = {
  receive: "Receive Stock",
  issue: "Issue Stock",
  reserve: "Reserve Stock",
  release: "Release Reservation",
  return: "Return Stock",
  adjust: "Adjust Stock",
  damage: "Mark as Damaged",
  quarantine: "Quarantine Stock",
};

// --- Computed ---
function criticalityLabel(level: string | null): string {
  if (!level) return "—";
  const n = Number(level);
  if (n === 1) return "Critical";
  if (n === 2) return "High";
  if (n === 3) return "Medium";
  return "Low";
}

function criticalityClass(level: string | null): string {
  if (!level) return "bg-gray-100 text-gray-700 dark:bg-gray-700/50 dark:text-gray-300";
  const n = Number(level);
  if (n === 1) return "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300";
  if (n === 2) return "bg-orange-100 text-orange-700 dark:bg-orange-900/40 dark:text-orange-300";
  if (n === 3) return "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/40 dark:text-yellow-300";
  return "bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300";
}

function impactLabel(impact: string): string {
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

function impactClass(impact: string): string {
  if (impact === "immediate_shutdown" || impact === "safety_critical") return "text-red-600 dark:text-red-400";
  if (impact === "shutdown_within_hours") return "text-orange-600 dark:text-orange-400";
  if (impact === "production_reduction") return "text-yellow-600 dark:text-yellow-400";
  return "text-green-600 dark:text-green-400";
}

const totalOnHand = computed(() => inventoryRecords.value.reduce((s, r) => s + r.quantity_on_hand, 0));
const totalReserved = computed(() => inventoryRecords.value.reduce((s, r) => s + r.reserved_quantity, 0));
const totalAvailable = computed(() => inventoryRecords.value.reduce((s, r) => s + r.available_quantity, 0));
const totalDamaged = computed(() => inventoryRecords.value.reduce((s, r) => s + r.damaged_quantity, 0));
const totalQuarantine = computed(() => inventoryRecords.value.reduce((s, r) => s + r.quarantine_quantity, 0));

function stockIndicator(): { label: string; icon: string; class: string } {
  if (part.value && part.value.required_quantity > 0 && totalAvailable.value === 0) {
    return { label: "Out of Stock", icon: "🔴", class: "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300" };
  }
  if (part.value && part.value.required_quantity > 0 && totalAvailable.value < part.value.required_quantity) {
    return { label: "Partial Stock", icon: "🟡", class: "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/40 dark:text-yellow-300" };
  }
  if (totalAvailable.value > 0) {
    return { label: "Available", icon: "🟢", class: "bg-green-100 text-green-700 dark:bg-green-900/40 dark:text-green-300" };
  }
  return { label: "No Stock", icon: "⚪", class: "bg-gray-100 text-gray-700 dark:bg-gray-700/50 dark:text-gray-300" };
}

// --- Data fetching ---
async function fetchAll(): Promise<void> {
  loading.value = true;
  error.value = null;
  try {
    const [partData, altsData] = await Promise.all([
      sparePartsApi.get(partId.value),
      sparePartsApi.alternatives(partId.value).catch(() => []),
    ]);
    part.value = partData;
    alternatives.value = altsData;

    // Fetch inventory for this spare part
    const invData = await inventoryApi.list({ spare_part: partId.value, page_size: 100 }).catch(() => ({ results: [] }));
    inventoryRecords.value = (invData as any).results ?? [];

    // Fetch recent transactions
    if (inventoryRecords.value.length > 0) {
      const txnData = await inventoryApi.history(inventoryRecords.value[0].id, { page_size: 20 }).catch(() => ({ results: [] }));
      transactions.value = (txnData as any).results ?? [];
    }
  } catch (err: any) {
    error.value = err.response?.data?.detail ?? "Failed to load spare part";
  } finally {
    loading.value = false;
  }
}

// --- Stock actions ---
function openStockModal(action: string, inventoryId?: string) {
  stockAction.value = action;
  stockForm.value = { quantity: 0, reference_number: "", notes: "" };
  stockFormError.value = null;
  selectedInventoryId.value = inventoryId ?? (inventoryRecords.value[0]?.id ?? null);
  showStockModal.value = true;
}

async function handleStockAction() {
  if (!selectedInventoryId.value) return;
  stockFormLoading.value = true;
  stockFormError.value = null;
  try {
    const id = selectedInventoryId.value;
    const data = stockForm.value;
    if (stockAction.value === "adjust") {
      await inventoryApi.adjust(id, { new_quantity: data.quantity, reference_number: data.reference_number, notes: data.notes });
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
      const fn = fnMap[stockAction.value];
      if (fn) await fn(id, data);
    }
    showStockModal.value = false;
    fetchAll();
  } catch (err: any) {
    stockFormError.value = err.response?.data?.detail ?? "Operation failed";
  } finally {
    stockFormLoading.value = false;
  }
}

const tabs = [
  { key: "overview" as const, label: "Overview", icon: "📋" },
  { key: "inventory" as const, label: `Inventory (${inventoryRecords.value.length})`, icon: "📦" },
  { key: "alternatives" as const, label: `Alternatives (${alternatives.value.length})`, icon: "🔄" },
  { key: "hierarchy" as const, label: "Hierarchy", icon: "🌳" },
];

onMounted(fetchAll);
</script>

<template>
  <div class="space-y-6">
    <LoadingState v-if="loading" message="Loading spare part…" full-screen />
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchAll" />

    <template v-else-if="part">
      <!-- Breadcrumb -->
      <div class="flex items-center gap-2 text-sm text-[var(--color-muted)]">
        <router-link to="/spare-parts" class="hover:text-primary-600">Spare Parts</router-link>
        <span>/</span>
        <span class="text-[var(--color-foreground)] font-medium">{{ part.part_number }}</span>
      </div>

      <!-- Header -->
      <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div class="flex items-center gap-4">
          <div class="flex h-14 w-14 items-center justify-center rounded-xl bg-amber-100 text-2xl dark:bg-amber-900/30">🔧</div>
          <div>
            <div class="flex items-center gap-3">
              <h1 class="text-2xl font-bold text-[var(--color-foreground)]">{{ part.part_number }}</h1>
              <StatusBadge :status="part.active ? 'active' : 'inactive'" size="md" />
              <span :class="[criticalityClass(part.criticality_level), 'rounded px-2 py-0.5 text-xs font-bold']">
                {{ criticalityLabel(part.criticality_level) }}
              </span>
            </div>
            <p class="text-sm text-[var(--color-muted)]">{{ part.short_description || part.description || "No description" }}</p>
          </div>
        </div>
        <div class="flex gap-2">
          <button class="btn-secondary" @click="router.back()">← Back</button>
        </div>
      </div>

      <!-- Stock indicator banner -->
      <div class="flex items-center gap-3 rounded-lg border border-[var(--color-border)] bg-[var(--color-card)] p-4">
        <span class="text-2xl">{{ stockIndicator().icon }}</span>
        <div>
          <span :class="[stockIndicator().class, 'rounded px-2 py-1 text-sm font-bold']">{{ stockIndicator().label }}</span>
          <span class="ml-3 text-sm text-[var(--color-muted)]">
            Available: <strong class="text-[var(--color-foreground)]">{{ totalAvailable }}</strong>
            / Required: <strong class="text-[var(--color-foreground)]">{{ part.required_quantity }}</strong>
          </span>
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

      <!-- ===== OVERVIEW ===== -->
      <div v-if="activeTab === 'overview'" class="space-y-6">
        <div class="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div class="card">
            <h3 class="card-title mb-4">Part Information</h3>
            <dl class="space-y-3 text-sm">
              <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Part Number</dt><dd class="font-medium text-[var(--color-foreground)]">{{ part.part_number }}</dd></div>
              <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Description</dt><dd class="font-medium text-[var(--color-foreground)]">{{ part.short_description || "—" }}</dd></div>
              <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Manufacturer</dt><dd class="font-medium text-[var(--color-foreground)]">{{ part.manufacturer || "—" }}</dd></div>
              <div class="flex justify-between"><dt class="text-[var(--color-muted)]">OEM</dt><dd class="font-medium text-[var(--color-foreground)]">{{ part.oem || "—" }}</dd></div>
              <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Material</dt><dd class="font-medium text-[var(--color-foreground)]">{{ part.material || "—" }}</dd></div>
              <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Unit</dt><dd class="font-medium text-[var(--color-foreground)]">{{ part.unit }}</dd></div>
            </dl>
          </div>
          <div class="card">
            <h3 class="card-title mb-4">Stock & Procurement</h3>
            <dl class="space-y-3 text-sm">
              <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Required Quantity</dt><dd class="font-medium text-[var(--color-foreground)]">{{ part.required_quantity }}</dd></div>
              <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Minimum Stock</dt><dd class="font-medium text-[var(--color-foreground)]">{{ part.minimum_stock }}</dd></div>
              <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Maximum Stock</dt><dd class="font-medium text-[var(--color-foreground)]">{{ part.maximum_stock }}</dd></div>
              <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Safety Stock</dt><dd class="font-medium text-[var(--color-foreground)]">{{ part.safety_stock }}</dd></div>
              <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Reorder Point</dt><dd class="font-medium text-[var(--color-foreground)]">{{ part.reorder_point }}</dd></div>
              <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Lead Time</dt><dd class="font-medium text-[var(--color-foreground)]">{{ part.lead_time_days }} days</dd></div>
              <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Unit Price</dt><dd class="font-medium text-[var(--color-foreground)]">{{ part.unit_price > 0 ? `$${part.unit_price.toLocaleString()} ${part.currency}` : "—" }}</dd></div>
              <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Repairable</dt><dd><StatusBadge :status="part.repairable ? 'active' : 'inactive'" /></dd></div>
            </dl>
          </div>
        </div>

        <!-- Impact -->
        <div class="card">
          <h3 class="card-title mb-2">Impact Assessment</h3>
          <div class="flex gap-6 text-sm">
            <div><span class="text-[var(--color-muted)]">Shutdown: </span><span :class="['font-medium', impactClass(part.shutdown_impact)]">{{ impactLabel(part.shutdown_impact) }}</span></div>
            <div><span class="text-[var(--color-muted)]">Safety: </span><StatusBadge :status="part.safety_impact ? 'danger' : 'neutral'" /></div>
            <div><span class="text-[var(--color-muted)]">Production: </span><StatusBadge :status="part.production_impact ? 'warning' : 'neutral'" /></div>
          </div>
        </div>

        <!-- Quick stats -->
        <div class="grid grid-cols-2 gap-4 sm:grid-cols-4">
          <div class="kpi-card"><p class="kpi-label">On Hand</p><p class="kpi-value text-2xl">{{ totalOnHand }}</p></div>
          <div class="kpi-card"><p class="kpi-label">Available</p><p class="kpi-value text-2xl">{{ totalAvailable }}</p></div>
          <div class="kpi-card"><p class="kpi-label">Reserved</p><p class="kpi-value text-2xl">{{ totalReserved }}</p></div>
          <div class="kpi-card"><p class="kpi-label">Alternatives</p><p class="kpi-value text-2xl">{{ alternatives.length }}</p></div>
        </div>
      </div>

      <!-- ===== INVENTORY ===== -->
      <div v-if="activeTab === 'inventory'" class="space-y-4">
        <div class="flex items-center justify-between">
          <h3 class="text-lg font-semibold text-[var(--color-foreground)]">Inventory Records</h3>
          <div class="flex gap-2">
            <button class="btn-primary btn-sm" @click="openStockModal('receive')">📦 Receive</button>
          </div>
        </div>

        <!-- Stock summary -->
        <div class="grid grid-cols-2 gap-4 sm:grid-cols-5">
          <div class="kpi-card"><p class="kpi-label">On Hand</p><p class="kpi-value text-xl">{{ totalOnHand }}</p></div>
          <div class="kpi-card"><p class="kpi-label">Reserved</p><p class="kpi-value text-xl">{{ totalReserved }}</p></div>
          <div class="kpi-card"><p class="kpi-label">Available</p><p class="kpi-value text-xl">{{ totalAvailable }}</p></div>
          <div class="kpi-card"><p class="kpi-label">Damaged</p><p class="kpi-value text-xl">{{ totalDamaged }}</p></div>
          <div class="kpi-card"><p class="kpi-label">Quarantine</p><p class="kpi-value text-xl">{{ totalQuarantine }}</p></div>
        </div>

        <div v-if="inventoryRecords.length === 0" class="card text-center py-8">
          <p class="text-sm text-[var(--color-muted)]">No inventory records for this spare part.</p>
        </div>

        <div v-else class="card overflow-hidden p-0">
          <table class="data-table">
            <thead>
              <tr>
                <th>Warehouse</th>
                <th class="text-center">On Hand</th>
                <th class="text-center">Reserved</th>
                <th class="text-center">Available</th>
                <th class="text-center">Damaged</th>
                <th class="text-center">Quarantine</th>
                <th class="text-center">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="inv in inventoryRecords" :key="inv.id">
                <td class="font-medium text-[var(--color-foreground)]">{{ inv.warehouse_code }}</td>
                <td class="text-center">{{ inv.quantity_on_hand }}</td>
                <td class="text-center">{{ inv.reserved_quantity }}</td>
                <td class="text-center font-bold" :class="inv.available_quantity > 0 ? 'text-green-600' : 'text-red-600'">{{ inv.available_quantity }}</td>
                <td class="text-center">{{ inv.damaged_quantity }}</td>
                <td class="text-center">{{ inv.quarantine_quantity }}</td>
                <td class="text-center">
                  <div class="flex items-center justify-center gap-1 flex-wrap">
                    <button class="btn-ghost btn-sm text-green-600" @click="openStockModal('receive', inv.id)">Receive</button>
                    <button class="btn-ghost btn-sm text-orange-600" @click="openStockModal('issue', inv.id)">Issue</button>
                    <button class="btn-ghost btn-sm text-blue-600" @click="openStockModal('reserve', inv.id)">Reserve</button>
                    <button class="btn-ghost btn-sm text-purple-600" @click="openStockModal('adjust', inv.id)">Adjust</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Recent transactions -->
        <div v-if="transactions.length > 0" class="card">
          <h3 class="card-title mb-4">Recent Transactions</h3>
          <div class="space-y-2">
            <div v-for="txn in transactions.slice(0, 10)" :key="txn.id" class="flex items-center justify-between border-b border-[var(--color-border)] py-2 text-sm last:border-0">
              <div class="flex items-center gap-3">
                <StatusBadge :status="txn.transaction_type === 'ISSUE' || txn.transaction_type === 'DAMAGE' ? 'danger' : txn.transaction_type === 'RECEIPT' || txn.transaction_type === 'RETURN' ? 'success' : 'info'" />
                <span class="text-[var(--color-muted)]">{{ txn.reference_number || txn.notes || "No reference" }}</span>
              </div>
              <div class="flex items-center gap-4">
                <span class="font-medium text-[var(--color-foreground)]">{{ txn.quantity }} {{ part.unit }}</span>
                <span class="text-xs text-[var(--color-muted)]">{{ new Date(txn.created_at).toLocaleDateString() }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- ===== ALTERNATIVES ===== -->
      <div v-if="activeTab === 'alternatives'" class="space-y-4">
        <h3 class="text-lg font-semibold text-[var(--color-foreground)]">Alternative Parts</h3>
        <div v-if="alternatives.length === 0" class="card text-center py-8">
          <p class="text-sm text-[var(--color-muted)]">No alternative parts defined.</p>
        </div>
        <div v-else class="space-y-3">
          <div v-for="alt in alternatives" :key="alt.id" class="card flex items-center gap-4">
            <div class="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-50 text-lg dark:bg-blue-900/30">🔄</div>
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-2">
                <span class="font-semibold text-[var(--color-foreground)]">{{ alt.alternative_part_number }}</span>
                <StatusBadge :status="alt.approved ? 'active' : 'inactive'" />
              </div>
              <p v-if="alt.compatibility_notes" class="text-xs text-[var(--color-muted)]">{{ alt.compatibility_notes }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- ===== HIERARCHY ===== -->
      <div v-if="activeTab === 'hierarchy'" class="space-y-4">
        <h3 class="text-lg font-semibold text-[var(--color-foreground)]">Asset Trace</h3>
        <div class="card">
          <div class="space-y-3 text-sm">
            <div v-if="part.turbine_tag" class="flex items-center gap-3">
              <span class="text-lg">🌀</span>
              <span class="font-bold text-[var(--color-foreground)]">{{ part.turbine_tag }}</span>
              <span class="text-[var(--color-muted)]">Turbine</span>
            </div>
            <div v-if="part.system_name" class="flex items-center gap-3 ml-6">
              <span class="text-lg">🔗</span>
              <span class="font-medium text-[var(--color-foreground)]">{{ part.system_name }}</span>
              <span class="text-[var(--color-muted)]">System</span>
            </div>
            <div v-if="part.equipment_tag" class="flex items-center gap-3 ml-12">
              <span class="text-lg">⚙️</span>
              <span class="font-medium text-[var(--color-foreground)]">{{ part.equipment_tag }}</span>
              <span class="text-[var(--color-muted)]">Equipment</span>
            </div>
            <div v-if="part.component_name" class="flex items-center gap-3 ml-16">
              <span class="text-lg">🔩</span>
              <span class="font-medium text-[var(--color-foreground)]">{{ part.component_name }}</span>
              <span class="text-[var(--color-muted)]">Component</span>
            </div>
            <div class="flex items-center gap-3 ml-20">
              <span class="text-lg">🔧</span>
              <span class="font-bold text-primary-600">{{ part.part_number }}</span>
              <span class="text-[var(--color-muted)]">Spare Part</span>
            </div>
          </div>
        </div>
      </div>
    </template>

    <!-- Stock Action Modal -->
    <Modal :open="showStockModal" :title="stockActionLabels[stockAction] ?? 'Stock Action'" max-width="max-w-md" @close="showStockModal = false">
      <form class="space-y-4" @submit.prevent="handleStockAction">
        <div v-if="stockFormError" class="rounded-md bg-red-50 p-3 text-sm text-red-700 dark:bg-red-900/30 dark:text-red-300">
          {{ stockFormError }}
        </div>
        <div class="form-group">
          <label class="label">{{ stockAction === 'adjust' ? 'New Quantity' : 'Quantity' }} *</label>
          <input v-model.number="stockForm.quantity" type="number" min="1" class="input" required />
        </div>
        <div class="form-group">
          <label class="label">Reference Number</label>
          <input v-model="stockForm.reference_number" class="input" placeholder="e.g. PO-2024-001" />
        </div>
        <div class="form-group">
          <label class="label">Notes</label>
          <textarea v-model="stockForm.notes" rows="2" class="input" placeholder="Optional notes…" />
        </div>
        <div class="flex justify-end gap-3 border-t border-[var(--color-border)] pt-4">
          <button type="button" class="btn-secondary" @click="showStockModal = false">Cancel</button>
          <button type="submit" class="btn-primary" :disabled="stockFormLoading">
            {{ stockFormLoading ? "Processing…" : "Confirm" }}
          </button>
        </div>
      </form>
    </Modal>
  </div>
</template>
