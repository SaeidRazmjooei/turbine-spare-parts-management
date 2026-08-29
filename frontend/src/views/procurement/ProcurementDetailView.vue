<script setup lang="ts">
/**
 * ProcurementDetailView
 *
 * Shows procurement request detail with:
 * - Status and priority display
 * - Items table with Part, Required, Available, Shortage, Criticality, Lead Time, Supplier, Price, Priority
 * - Status transition actions (Submit, Approve, Reject, Mark Ordered, Receive)
 * - Confirmation for destructive actions
 */
import { ref, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { procurementApi } from "@/services/procurement";
import { LoadingState, ErrorState, StatusBadge, Modal, ConfirmDialog } from "@/components/ui";
import type { ProcurementRequest } from "@/types/procurement";

const route = useRoute();
const router = useRouter();
const requestId = computed(() => route.params.id as string);

const request = ref<ProcurementRequest | null>(null);
const loading = ref(true);
const error = ref<string | null>(null);

// Transition modal
const showTransitionModal = ref(false);
const transitionTarget = ref("");
const transitionNotes = ref("");
const transitionLoading = ref(false);
const transitionError = ref<string | null>(null);

// Confirm dialog
const showConfirm = ref(false);
const confirmAction = ref("");

const priorityMap: Record<number, { label: string; class: string }> = {
  1: { label: "Very High", class: "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300" },
  2: { label: "High", class: "bg-orange-100 text-orange-700 dark:bg-orange-900/40 dark:text-orange-300" },
  3: { label: "Medium", class: "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/40 dark:text-yellow-300" },
  4: { label: "Low", class: "bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300" },
  5: { label: "Very Low", class: "bg-gray-100 text-gray-700 dark:bg-gray-700/50 dark:text-gray-300" },
};

const transitionLabels: Record<string, string> = {
  pending_approval: "Submit for Approval",
  approved: "Approve",
  rejected: "Reject",
  ordered: "Mark as Ordered",
  partially_received: "Mark Partially Received",
  completed: "Mark as Completed",
  cancelled: "Cancel",
  draft: "Reopen as Draft",
};

const isDestructive = (action: string) => ["rejected", "cancelled"].includes(action);

function formatCurrency(v: number): string { return v > 0 ? `$${v.toLocaleString()}` : "—"; }

function startTransition(target: string) {
  transitionTarget.value = target;
  transitionNotes.value = "";
  transitionError.value = null;
  if (isDestructive(target)) { showConfirm.value = true; confirmAction.value = target; }
  else { showTransitionModal.value = true; }
}

function confirmTransition() {
  showConfirm.value = false;
  transitionTarget.value = confirmAction.value;
  showTransitionModal.value = true;
}

async function executeTransition() {
  if (!request.value) return;
  transitionLoading.value = true; transitionError.value = null;
  try {
    await procurementApi.transition(request.value.id, transitionTarget.value, transitionNotes.value);
    showTransitionModal.value = false;
    fetchRequest();
  } catch (err: any) { transitionError.value = err.response?.data?.detail ?? "Transition failed"; }
  finally { transitionLoading.value = false; }
}

async function fetchRequest() {
  loading.value = true; error.value = null;
  try { request.value = await procurementApi.get(requestId.value); }
  catch (err: any) { error.value = err.response?.data?.detail ?? "Failed to load request"; }
  finally { loading.value = false; }
}

onMounted(fetchRequest);
</script>

<template>
  <div class="space-y-6">
    <LoadingState v-if="loading" message="Loading request…" full-screen />
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchRequest" />

    <template v-else-if="request">
      <div class="flex items-center gap-2 text-sm text-[var(--color-muted)]">
        <router-link to="/procurement" class="hover:text-primary-600">Procurement</router-link>
        <span>/</span>
        <span class="text-[var(--color-foreground)] font-medium">{{ request.request_number }}</span>
      </div>

      <!-- Header -->
      <div class="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <div class="flex items-center gap-3">
            <h1 class="text-2xl font-bold text-[var(--color-foreground)]">{{ request.request_number }}</h1>
            <StatusBadge :status="request.status" size="md" />
            <span :class="[priorityMap[request.priority]?.class ?? '', 'rounded px-2 py-0.5 text-xs font-bold']">
              {{ priorityMap[request.priority]?.label ?? '—' }}
            </span>
          </div>
          <p class="text-sm text-[var(--color-muted)]">{{ request.title }}</p>
        </div>
        <button class="btn-secondary" @click="router.back()">← Back</button>
      </div>

      <!-- Action buttons -->
      <div v-if="request.allowed_transitions.length > 0" class="flex flex-wrap gap-2">
        <button
          v-for="transition in request.allowed_transitions"
          :key="transition"
          :class="[
            'btn btn-sm',
            transition === 'approved' ? 'bg-green-600 text-white hover:bg-green-700' :
            transition === 'rejected' ? 'bg-red-600 text-white hover:bg-red-700' :
            transition === 'ordered' ? 'bg-blue-600 text-white hover:bg-blue-700' :
            transition === 'completed' ? 'bg-emerald-600 text-white hover:bg-emerald-700' :
            'btn-primary'
          ]"
          @click="startTransition(transition)"
        >
          {{ transitionLabels[transition] ?? transition.replace(/_/g, ' ').replace(/\b\w/g, (c: string) => c.toUpperCase()) }}
        </button>
      </div>

      <!-- Info grid -->
      <div class="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div class="card">
          <h3 class="card-title mb-4">Request Details</h3>
          <dl class="space-y-3 text-sm">
            <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Requested By</dt><dd class="font-medium text-[var(--color-foreground)]">{{ request.requested_by_name || "—" }}</dd></div>
            <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Needed By</dt><dd class="font-medium text-[var(--color-foreground)]">{{ request.needed_by_date || "—" }}</dd></div>
            <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Total Items</dt><dd class="font-medium text-[var(--color-foreground)]">{{ request.item_count }}</dd></div>
            <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Total Shortage</dt><dd class="font-bold text-red-600 dark:text-red-400">{{ request.total_shortage }} units</dd></div>
            <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Estimated Cost</dt><dd class="font-bold text-[var(--color-foreground)]">{{ formatCurrency(request.total_estimated_cost) }}</dd></div>
          </dl>
        </div>
        <div class="card" v-if="request.description || request.justification">
          <h3 class="card-title mb-2">Description</h3>
          <p class="text-sm text-[var(--color-muted)]">{{ request.description || request.justification }}</p>
        </div>
      </div>

      <!-- Items Table -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">Request Items ({{ request.items.length }})</h3>
        </div>
        <div v-if="request.items.length === 0" class="py-8 text-center text-sm text-[var(--color-muted)]">No items in this request.</div>
        <div v-else class="overflow-x-auto">
          <table class="data-table">
            <thead>
              <tr>
                <th>Part</th>
                <th class="text-center">Required</th>
                <th class="text-center">Available</th>
                <th class="text-center">Shortage</th>
                <th class="text-center">Criticality</th>
                <th class="text-center">Lead Time</th>
                <th>Supplier</th>
                <th class="text-right">Price</th>
                <th class="text-center">Priority</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in request.items" :key="item.id">
                <td class="font-medium text-[var(--color-foreground)]">{{ item.spare_part_number }}</td>
                <td class="text-center">{{ item.quantity_required }}</td>
                <td class="text-center">{{ item.quantity_on_hand }}</td>
                <td class="text-center font-bold" :class="item.shortage > 0 ? 'text-red-600 dark:text-red-400' : 'text-green-600'">{{ item.shortage }}</td>
                <td class="text-center">
                  <span :class="[priorityMap[item.priority]?.class ?? '', 'rounded px-1.5 py-0.5 text-[10px] font-bold']">
                    {{ priorityMap[item.priority]?.label ?? '—' }}
                  </span>
                </td>
                <td class="text-center text-sm">{{ item.lead_time_days }}d</td>
                <td class="text-sm text-[var(--color-muted)]">{{ item.supplier ? "—" : "Not assigned" }}</td>
                <td class="text-right text-sm">{{ formatCurrency(item.unit_price) }}</td>
                <td class="text-center">
                  <span :class="[priorityMap[item.priority]?.class ?? '', 'rounded px-1.5 py-0.5 text-[10px] font-bold']">
                    {{ priorityMap[item.priority]?.label ?? '—' }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>

    <!-- Transition Modal -->
    <Modal :open="showTransitionModal" :title="transitionLabels[transitionTarget] ?? 'Status Transition'" max-width="max-w-md" @close="showTransitionModal = false">
      <form class="space-y-4" @submit.prevent="executeTransition">
        <div v-if="transitionError" class="rounded-md bg-red-50 p-3 text-sm text-red-700 dark:bg-red-900/30 dark:text-red-300">{{ transitionError }}</div>
        <p class="text-sm text-[var(--color-muted)]">
          Change status from <strong>{{ request?.status?.replace(/_/g, ' ') }}</strong> to <strong>{{ transitionTarget.replace(/_/g, ' ') }}</strong>?
        </p>
        <div class="form-group">
          <label class="label">Notes (optional)</label>
          <textarea v-model="transitionNotes" rows="2" class="input" placeholder="Add notes…" />
        </div>
        <div class="flex justify-end gap-3 border-t border-[var(--color-border)] pt-4">
          <button type="button" class="btn-secondary" @click="showTransitionModal = false">Cancel</button>
          <button type="submit" class="btn-primary" :disabled="transitionLoading">
            {{ transitionLoading ? "Processing…" : "Confirm" }}
          </button>
        </div>
      </form>
    </Modal>

    <!-- Confirm Dialog -->
    <ConfirmDialog :open="showConfirm" title="Confirm Action"
      :message="`Are you sure you want to ${confirmAction.replace(/_/g, ' ')} this request?`"
      :confirm-text="transitionLabels[confirmAction] ?? 'Confirm'" variant="danger"
      @confirm="confirmTransition" @cancel="showConfirm = false" />
  </div>
</template>
