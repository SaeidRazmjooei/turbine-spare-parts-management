<script setup lang="ts">
/**
 * SupplierDetailView
 *
 * Shows supplier details with contact info, rating,
 * parts supplied table, and lead time data.
 */
import { ref, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { suppliersApi } from "@/services/procurement";
import { LoadingState, ErrorState, StatusBadge } from "@/components/ui";
import type { Supplier } from "@/types/procurement";

const route = useRoute();
const router = useRouter();
const supplierId = computed(() => route.params.id as string);

const supplier = ref<Supplier | null>(null);
const loading = ref(true);
const error = ref<string | null>(null);

function renderStars(rating: number): string { return "★".repeat(rating) + "☆".repeat(5 - rating); }
function formatCurrency(v: number): string { return v > 0 ? `$${v.toLocaleString()}` : "—"; }

async function fetchSupplier() {
  loading.value = true; error.value = null;
  try { supplier.value = await suppliersApi.get(supplierId.value); }
  catch (err: any) { error.value = err.response?.data?.detail ?? "Failed to load supplier"; }
  finally { loading.value = false; }
}

onMounted(fetchSupplier);
</script>

<template>
  <div class="space-y-6">
    <LoadingState v-if="loading" message="Loading supplier…" full-screen />
    <ErrorState v-else-if="error" :message="error" :on-retry="fetchSupplier" />

    <template v-else-if="supplier">
      <div class="flex items-center gap-2 text-sm text-[var(--color-muted)]">
        <router-link to="/suppliers" class="hover:text-primary-600">Suppliers</router-link>
        <span>/</span>
        <span class="text-[var(--color-foreground)] font-medium">{{ supplier.code }}</span>
      </div>

      <!-- Header -->
      <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div class="flex items-center gap-4">
          <div class="flex h-14 w-14 items-center justify-center rounded-xl bg-indigo-100 text-2xl dark:bg-indigo-900/30">🤝</div>
          <div>
            <div class="flex items-center gap-3">
              <h1 class="text-2xl font-bold text-[var(--color-foreground)]">{{ supplier.name }}</h1>
              <StatusBadge :status="supplier.active ? 'active' : 'inactive'" size="md" />
            </div>
            <p class="text-sm text-[var(--color-muted)]">{{ supplier.code }} — {{ supplier.city }}, {{ supplier.country }}</p>
          </div>
        </div>
        <button class="btn-secondary" @click="router.back()">← Back</button>
      </div>

      <!-- Info grid -->
      <div class="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div class="card">
          <h3 class="card-title mb-4">Contact Information</h3>
          <dl class="space-y-3 text-sm">
            <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Contact Person</dt><dd class="font-medium text-[var(--color-foreground)]">{{ supplier.contact_person || "—" }}</dd></div>
            <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Email</dt><dd class="font-medium text-[var(--color-foreground)]">{{ supplier.email || "—" }}</dd></div>
            <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Phone</dt><dd class="font-medium text-[var(--color-foreground)]">{{ supplier.phone || "—" }}</dd></div>
            <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Address</dt><dd class="font-medium text-[var(--color-foreground)]">{{ supplier.address || "—" }}</dd></div>
            <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Website</dt><dd class="font-medium text-[var(--color-foreground)]">{{ supplier.website || "—" }}</dd></div>
          </dl>
        </div>
        <div class="card">
          <h3 class="card-title mb-4">Business Details</h3>
          <dl class="space-y-3 text-sm">
            <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Rating</dt><dd class="text-amber-500 text-lg">{{ renderStars(supplier.rating) }}</dd></div>
            <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Lead Time</dt><dd class="font-medium text-[var(--color-foreground)]">{{ supplier.lead_time_days }} days</dd></div>
            <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Payment Terms</dt><dd class="font-medium text-[var(--color-foreground)]">{{ supplier.payment_terms || "—" }}</dd></div>
            <div class="flex justify-between"><dt class="text-[var(--color-muted)]">Parts Supplied</dt><dd class="font-bold text-[var(--color-foreground)]">{{ supplier.parts_count }}</dd></div>
          </dl>
        </div>
      </div>

      <!-- Parts supplied -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">Parts Supplied ({{ supplier.parts.length }})</h3>
        </div>
        <div v-if="supplier.parts.length === 0" class="py-8 text-center text-sm text-[var(--color-muted)]">No parts linked to this supplier.</div>
        <div v-else class="overflow-x-auto">
          <table class="data-table">
            <thead>
              <tr>
                <th>Spare Part</th>
                <th>Supplier Part #</th>
                <th class="text-right">Unit Price</th>
                <th class="text-center">Lead Time</th>
                <th class="text-center">MOQ</th>
                <th class="text-center">Preferred</th>
                <th class="text-center">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="part in supplier.parts" :key="part.id">
                <td class="font-medium text-[var(--color-foreground)]">{{ part.spare_part_number }}</td>
                <td class="text-sm text-[var(--color-muted)]">{{ part.supplier_part_number || "—" }}</td>
                <td class="text-right text-sm">{{ formatCurrency(part.unit_price) }}</td>
                <td class="text-center text-sm">{{ part.lead_time_days }}d</td>
                <td class="text-center text-sm">{{ part.minimum_order_quantity }}</td>
                <td class="text-center"><StatusBadge :status="part.preferred ? 'active' : 'inactive'" /></td>
                <td class="text-center"><StatusBadge :status="part.active ? 'active' : 'inactive'" /></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Notes -->
      <div v-if="supplier.notes" class="card">
        <h3 class="card-title mb-2">Notes</h3>
        <p class="text-sm text-[var(--color-muted)]">{{ supplier.notes }}</p>
      </div>
    </template>
  </div>
</template>
