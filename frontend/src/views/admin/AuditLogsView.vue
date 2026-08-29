<script setup lang="ts">
import { ref, onMounted, computed } from "vue";
import { auditLogsApi } from "@/services/notifications";
import type { AuditLog, PaginatedResponse } from "@/types/notifications";

const logs = ref<AuditLog[]>([]);
const totalCount = ref(0);
const loading = ref(true);
const currentPage = ref(1);
const pageSize = 25;

// Filters
const searchQuery = ref("");
const filterAction = ref("");
const filterUser = ref("");
const filterDateFrom = ref("");
const filterDateTo = ref("");

const actionOptions = [
  { value: "", label: "All Actions" },
  { value: "create", label: "Create" },
  { value: "update", label: "Update" },
  { value: "delete", label: "Delete" },
  { value: "view", label: "View" },
  { value: "export", label: "Export" },
  { value: "approve", label: "Approve" },
  { value: "reject", label: "Reject" },
];

const actionColors: Record<string, string> = {
  create: "bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300",
  update: "bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-300",
  delete: "bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-300",
  view: "bg-gray-100 text-gray-800 dark:bg-gray-800 dark:text-gray-300",
  export: "bg-purple-100 text-purple-800 dark:bg-purple-900/30 dark:text-purple-300",
  approve: "bg-emerald-100 text-emerald-800 dark:bg-emerald-900/30 dark:text-emerald-300",
  reject: "bg-orange-100 text-orange-800 dark:bg-orange-900/30 dark:text-orange-300",
};

const totalPages = computed(() => Math.ceil(totalCount.value / pageSize));

const hasChanges = (changes: Record<string, unknown>): boolean => {
  return changes && Object.keys(changes).length > 0;
};

const formatChanges = (changes: Record<string, unknown>): string => {
  if (!changes || typeof changes !== "object") return "";
  const parts: string[] = [];
  for (const [key, value] of Object.entries(changes)) {
    if (value && typeof value === "object" && "old" in (value as Record<string, unknown>) && "new" in (value as Record<string, unknown>)) {
      const v = value as { old: unknown; new: unknown };
      parts.push(`${key}: ${v.old} → ${v.new}`);
    } else {
      parts.push(`${key}: ${JSON.stringify(value)}`);
    }
  }
  return parts.join("; ");
};

async function fetchLogs(): Promise<void> {
  loading.value = true;
  try {
    const params: Record<string, unknown> = {
      page: currentPage.value,
      page_size: pageSize,
    };
    if (searchQuery.value) params.search = searchQuery.value;
    if (filterAction.value) params.action = filterAction.value;
    if (filterUser.value) params.user = filterUser.value;
    if (filterDateFrom.value) params.timestamp_after = filterDateFrom.value;
    if (filterDateTo.value) params.timestamp_before = filterDateTo.value;

    const response = await auditLogsApi.list(params);
    const data: PaginatedResponse<AuditLog> = response.data;
    logs.value = data.results ?? [];
    totalCount.value = data.count ?? 0;
  } catch {
    logs.value = [];
    totalCount.value = 0;
  } finally {
    loading.value = false;
  }
}

function applyFilters(): void {
  currentPage.value = 1;
  fetchLogs();
}

function clearFilters(): void {
  searchQuery.value = "";
  filterAction.value = "";
  filterUser.value = "";
  filterDateFrom.value = "";
  filterDateTo.value = "";
  currentPage.value = 1;
  fetchLogs();
}

function goToPage(page: number): void {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page;
    fetchLogs();
  }
}

function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleString();
}

onMounted(fetchLogs);
</script>

<template>
  <div class="space-y-6">
    <!-- Page header -->
    <div>
      <h1 class="text-2xl font-bold text-[var(--color-foreground)]">Audit Logs</h1>
      <p class="mt-1 text-sm text-[var(--color-muted)]">
        Track all system actions and changes
      </p>
    </div>

    <!-- Filters -->
    <div class="rounded-xl border border-[var(--color-border)] bg-[var(--color-card)] p-4">
      <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-5">
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search object..."
          class="form-input"
          @keyup.enter="applyFilters"
        />
        <select v-model="filterAction" class="form-select" @change="applyFilters">
          <option v-for="opt in actionOptions" :key="opt.value" :value="opt.value">
            {{ opt.label }}
          </option>
        </select>
        <input
          v-model="filterUser"
          type="text"
          placeholder="User ID"
          class="form-input"
          @keyup.enter="applyFilters"
        />
        <input
          v-model="filterDateFrom"
          type="date"
          class="form-input"
          @change="applyFilters"
        />
        <input
          v-model="filterDateTo"
          type="date"
          class="form-input"
          @change="applyFilters"
        />
      </div>
      <div class="mt-3 flex gap-2">
        <button class="btn btn-primary btn-sm" @click="applyFilters">Search</button>
        <button class="btn btn-ghost btn-sm" @click="clearFilters">Clear</button>
      </div>
    </div>

    <!-- Audit log table -->
    <div class="rounded-xl border border-[var(--color-border)] bg-[var(--color-card)]">
      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead>
            <tr class="border-b border-[var(--color-border)] text-left">
              <th class="px-4 py-3 font-medium text-[var(--color-muted)]">Timestamp</th>
              <th class="px-4 py-3 font-medium text-[var(--color-muted)]">User</th>
              <th class="px-4 py-3 font-medium text-[var(--color-muted)]">Action</th>
              <th class="px-4 py-3 font-medium text-[var(--color-muted)]">Object</th>
              <th class="px-4 py-3 font-medium text-[var(--color-muted)]">Changes</th>
              <th class="px-4 py-3 font-medium text-[var(--color-muted)]">IP Address</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-[var(--color-border)]">
            <!-- Loading -->
            <tr v-if="loading">
              <td colspan="6" class="px-4 py-12 text-center">
                <div class="flex items-center justify-center gap-2">
                  <div class="h-5 w-5 animate-spin rounded-full border-2 border-primary-600 border-t-transparent" />
                  <span class="text-sm text-[var(--color-muted)]">Loading audit logs...</span>
                </div>
              </td>
            </tr>
            <!-- Empty -->
            <tr v-else-if="logs.length === 0">
              <td colspan="6" class="px-4 py-12 text-center">
                <p class="text-sm text-[var(--color-muted)]">No audit logs found</p>
              </td>
            </tr>
            <!-- Rows -->
            <tr
              v-for="log in logs"
              :key="log.id"
              class="hover:bg-[var(--color-muted)]/30 transition-colors"
            >
              <td class="whitespace-nowrap px-4 py-3 text-xs text-[var(--color-muted)]">
                {{ formatDate(log.timestamp) }}
              </td>
              <td class="px-4 py-3 font-medium text-[var(--color-foreground)]">
                {{ log.user_display ?? `User #${log.user}` }}
              </td>
              <td class="px-4 py-3">
                <span
                  :class="[
                    'inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium capitalize',
                    actionColors[log.action] ?? 'bg-gray-100 text-gray-800',
                  ]"
                >
                  {{ log.action }}
                </span>
              </td>
              <td class="max-w-xs truncate px-4 py-3 text-[var(--color-foreground)]">
                {{ log.object_repr || "—" }}
              </td>
              <td class="max-w-xs px-4 py-3 text-xs text-[var(--color-muted)]">
                <template v-if="hasChanges(log.changes)">
                  <span :title="formatChanges(log.changes)" class="cursor-help">
                    {{ formatChanges(log.changes).slice(0, 60) }}{{ formatChanges(log.changes).length > 60 ? "…" : "" }}
                  </span>
                </template>
                <template v-else>—</template>
              </td>
              <td class="whitespace-nowrap px-4 py-3 text-xs text-[var(--color-muted)]">
                {{ log.ip_address ?? "—" }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div
        v-if="totalPages > 1"
        class="flex items-center justify-between border-t border-[var(--color-border)] px-4 py-3"
      >
        <p class="text-xs text-[var(--color-muted)]">
          Page {{ currentPage }} of {{ totalPages }} ({{ totalCount }} entries)
        </p>
        <div class="flex gap-1">
          <button
            :disabled="currentPage <= 1"
            class="btn btn-ghost btn-sm"
            @click="goToPage(currentPage - 1)"
          >
            ← Prev
          </button>
          <button
            :disabled="currentPage >= totalPages"
            class="btn btn-ghost btn-sm"
            @click="goToPage(currentPage + 1)"
          >
            Next →
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
