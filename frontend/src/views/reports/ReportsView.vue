<script setup lang="ts">
/**
 * ReportsView — Report selector, data preview, export, and import management.
 * All data comes from the Django REST API.
 */
import { ref, onMounted } from 'vue'
import type { ReportType, ReportData, ImportHistory } from '@/types/reports'
import { reportsApi, importApi } from '@/services/reports'

const reports = ref<ReportType[]>([])
const selectedReport = ref<string>('')
const reportData = ref<ReportData | null>(null)
const loading = ref(false)
const loadingReport = ref(false)
const searchQuery = ref('')
const sortColumn = ref('')
const sortDirection = ref<'asc' | 'desc'>('asc')

// Import state
const importHistory = ref<ImportHistory[]>([])
const loadingHistory = ref(false)
const showImportTab = ref(false)
const uploadFile = ref<File | null>(null)
const validating = ref(false)
const validationResult = ref<{
  id: string
  valid_rows: number
  invalid_rows: number
  total_rows: number
  validation_errors: Array<{ row: number; column: string; message: string }>
} | null>(null)
const importing = ref(false)
const uploadError = ref('')
const allowPartialImport = ref(false)

// Filter state
const filters = ref<Record<string, string>>({})

onMounted(async () => {
  await loadReports()
})

async function loadReports() {
  loading.value = true
  try {
    const response = await reportsApi.listReports()
    reports.value = response.data.reports
  } catch {
    // Silently handle — empty state will show
  } finally {
    loading.value = false
  }
}

async function selectReport(key: string) {
  selectedReport.value = key
  reportData.value = null
  loadingReport.value = true
  sortColumn.value = ''
  sortDirection.value = 'asc'
  filters.value = {}
  searchQuery.value = ''

  try {
    const response = await reportsApi.generateReport(key)
    reportData.value = response.data
  } catch {
    reportData.value = null
  } finally {
    loadingReport.value = false
  }
}

async function exportReport(format: 'csv' | 'excel') {
  if (!selectedReport.value) return
  try {
    const blob = await reportsApi.exportReport(selectedReport.value, format, filters.value)
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${selectedReport.value}.${format === 'csv' ? 'csv' : 'xlsx'}`
    document.body.appendChild(a)
    a.click()
    window.URL.revokeObjectURL(url)
    document.body.removeChild(a)
  } catch {
    // Export failed silently
  }
}

function sortBy(column: string) {
  if (sortColumn.value === column) {
    sortDirection.value = sortDirection.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortColumn.value = column
    sortDirection.value = 'asc'
  }
}

function getSortedRows(): Array<Record<string, unknown>> {
  if (!reportData.value?.rows) return []
  let rows = [...reportData.value.rows]

  // Search filter
  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase()
    rows = rows.filter((row) =>
      Object.values(row).some(
        (val) => val !== null && val !== undefined && String(val).toLowerCase().includes(q),
      ),
    )
  }

  // Sort
  if (sortColumn.value) {
    rows.sort((a, b) => {
      const aVal = a[sortColumn.value] ?? ''
      const bVal = b[sortColumn.value] ?? ''
      const cmp = String(aVal).localeCompare(String(bVal), undefined, { numeric: true })
      return sortDirection.value === 'asc' ? cmp : -cmp
    })
  }

  return rows
}

function getReportTitle(): string {
  if (!selectedReport.value) return ''
  const found = reports.value.find((r) => r.key === selectedReport.value)
  return found?.title ?? selectedReport.value
}

function getStatusClass(value: unknown): string {
  const s = String(value).toLowerCase()
  if (s.includes('critical') || s.includes('out of stock') || s.includes('shortage') || s === 'failed')
    return 'badge-danger'
  if (s.includes('warning') || s.includes('partial') || s.includes('at risk') || s.includes('pending'))
    return 'badge-warning'
  if (s.includes('ok') || s.includes('available') || s.includes('completed') || s.includes('validated'))
    return 'badge-success'
  return 'badge-neutral'
}

// ── Import functions ───────────────────────────────────────────────────

async function loadImportHistory() {
  loadingHistory.value = true
  try {
    const response = await importApi.getHistory()
    importHistory.value = response.data.history
  } catch {
    // Silently handle
  } finally {
    loadingHistory.value = false
  }
}

function handleFileSelect(event: Event) {
  const input = event.target as HTMLInputElement
  uploadFile.value = input.files?.[0] ?? null
  validationResult.value = null
  uploadError.value = ''
}

async function validateImport() {
  if (!uploadFile.value) return
  validating.value = true
  uploadError.value = ''
  validationResult.value = null

  try {
    const response = await importApi.validateSpareParts(uploadFile.value)
    validationResult.value = response.data
    await loadImportHistory()
  } catch (err: unknown) {
    const axiosErr = err as { response?: { data?: { detail?: string } } }
    uploadError.value = axiosErr.response?.data?.detail || 'Validation failed'
  } finally {
    validating.value = false
  }
}

async function confirmImport() {
  if (!validationResult.value?.id) return
  importing.value = true

  try {
    await importApi.confirmImport(validationResult.value.id, allowPartialImport.value)
    validationResult.value = null
    uploadFile.value = null
    allowPartialImport.value = false
    await loadImportHistory()
  } catch (err: unknown) {
    const axiosErr = err as { response?: { data?: { detail?: string } } }
    uploadError.value = axiosErr.response?.data?.detail || 'Import failed'
  } finally {
    importing.value = false
  }
}

function getImportStatusClass(status: string): string {
  switch (status) {
    case 'completed':
      return 'badge-success'
    case 'partial':
      return 'badge-warning'
    case 'failed':
      return 'badge-danger'
    case 'validated':
      return 'badge-info'
    default:
      return 'badge-neutral'
  }
}

function formatImportStatus(status: string): string {
  return status.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
}
</script>

<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-900 dark:text-white">Reports & Import</h1>
        <p class="mt-1 text-sm text-gray-500 dark:text-gray-400">
          Generate, export, and import data across all business domains.
        </p>
      </div>
      <div class="flex space-x-3">
        <button
          :class="['px-4 py-2 rounded-lg text-sm font-medium transition-colors',
            !showImportTab ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-700 hover:bg-gray-200 dark:bg-gray-700 dark:text-gray-300 dark:hover:bg-gray-600']"
          @click="showImportTab = false; selectReport('');"
        >
          📊 Reports
        </button>
        <button
          :class="['px-4 py-2 rounded-lg text-sm font-medium transition-colors',
            showImportTab ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-700 hover:bg-gray-200 dark:bg-gray-700 dark:text-gray-300 dark:hover:bg-gray-600']"
          @click="showImportTab = true; loadImportHistory();"
        >
          📥 Import
        </button>
      </div>
    </div>

    <!-- ═══════════════ Reports Tab ═══════════════ -->
    <template v-if="!showImportTab">
      <!-- Report selector grid -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        <div
          v-for="report in reports"
          :key="report.key"
          :class="[
            'p-4 rounded-xl border-2 cursor-pointer transition-all duration-200 hover:shadow-md',
            selectedReport === report.key
              ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20 dark:border-blue-400'
              : 'border-gray-200 bg-white hover:border-blue-300 dark:border-gray-700 dark:bg-gray-800 dark:hover:border-blue-500',
          ]"
          @click="selectReport(report.key)"
        >
          <div class="text-sm font-semibold text-gray-900 dark:text-white">
            {{ report.title }}
          </div>
          <div class="mt-1 text-xs text-gray-500 dark:text-gray-400">
            {{ report.category.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase()) }}
          </div>
        </div>
      </div>

      <!-- Report results -->
      <template v-if="selectedReport">
        <div v-if="loadingReport" class="card flex items-center justify-center py-16">
          <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          <span class="ml-3 text-gray-500">Generating report…</span>
        </div>

        <template v-else-if="reportData">
          <!-- Toolbar -->
          <div class="card">
            <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 p-4">
              <div>
                <h2 class="text-lg font-semibold text-gray-900 dark:text-white">
                  {{ getReportTitle() }}
                </h2>
                <p class="text-sm text-gray-500 dark:text-gray-400">
                  {{ reportData.count }} record{{ reportData.count !== 1 ? 's' : '' }}
                </p>
              </div>

              <div class="flex items-center gap-3">
                <input
                  v-model="searchQuery"
                  type="text"
                  placeholder="Search…"
                  class="input w-64"
                />
                <button class="btn-secondary text-sm" @click="exportReport('csv')">
                  📄 CSV
                </button>
                <button class="btn-primary text-sm" @click="exportReport('excel')">
                  📊 Excel
                </button>
              </div>
            </div>

            <!-- Data table -->
            <div class="overflow-x-auto">
              <table class="data-table w-full">
                <thead>
                  <tr>
                    <th
                      v-for="header in reportData.headers"
                      :key="header"
                      class="cursor-pointer select-none hover:bg-gray-100 dark:hover:bg-gray-700"
                      @click="sortBy(header)"
                    >
                      <div class="flex items-center gap-1">
                        {{ header }}
                        <span v-if="sortColumn === header" class="text-blue-600">
                          {{ sortDirection === 'asc' ? '↑' : '↓' }}
                        </span>
                      </div>
                    </th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="(row, idx) in getSortedRows()"
                    :key="idx"
                    class="border-t border-gray-100 dark:border-gray-700"
                  >
                    <td
                      v-for="header in reportData.headers"
                      :key="header"
                      class="px-4 py-3 text-sm"
                    >
                      <span
                        v-if="header.toLowerCase() === 'status'"
                        :class="['badge text-xs px-2 py-0.5 rounded-full', getStatusClass(row[header])]"
                      >
                        {{ row[header] ?? '—' }}
                      </span>
                      <span v-else-if="typeof row[header] === 'number'" class="font-mono">
                        {{ row[header] === 0 ? '—' : row[header] }}
                      </span>
                      <span v-else>
                        {{ row[header] ?? '—' }}
                      </span>
                    </td>
                  </tr>
                  <tr v-if="getSortedRows().length === 0">
                    <td :colspan="reportData.headers.length" class="text-center py-8 text-gray-400">
                      No records found
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Summary section for inventory valuation -->
          <div
            v-if="reportData.summary && 'total_value' in reportData.summary"
            class="card p-4"
          >
            <h3 class="text-sm font-semibold text-gray-900 dark:text-white mb-3">
              Summary — Total Inventory Value
            </h3>
            <div class="text-2xl font-bold text-blue-600 dark:text-blue-400">
              ${{ (reportData.summary.total_value as number).toLocaleString('en-US', { minimumFractionDigits: 2 }) }}
            </div>
            <div
              v-if="reportData.summary.by_warehouse"
              class="mt-4 grid grid-cols-2 sm:grid-cols-4 gap-4"
            >
              <div
                v-for="wh in reportData.summary.by_warehouse as Array<{ warehouse: string; value: number; count: number; qty: number }>"
                :key="wh.warehouse"
                class="p-3 rounded-lg bg-gray-50 dark:bg-gray-800"
              >
                <div class="text-xs text-gray-500 dark:text-gray-400">{{ wh.warehouse }}</div>
                <div class="text-lg font-bold text-gray-900 dark:text-white">
                  ${{ wh.value.toLocaleString('en-US', { minimumFractionDigits: 2 }) }}
                </div>
                <div class="text-xs text-gray-400">{{ wh.count }} records · {{ wh.qty }} units</div>
              </div>
            </div>
          </div>
        </template>
      </template>
    </template>

    <!-- ═══════════════ Import Tab ═══════════════ -->
    <template v-if="showImportTab">
      <!-- Upload area -->
      <div class="card p-6">
        <h2 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">
          📥 Import Spare Parts from Excel
        </h2>

        <div class="space-y-4">
          <div>
            <label class="label">Select Excel File (.xlsx)</label>
            <input
              type="file"
              accept=".xlsx,.xls"
              class="input"
              @change="handleFileSelect"
            />
          </div>

          <div class="flex items-center gap-3">
            <label class="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400">
              <input
                v-model="allowPartialImport"
                type="checkbox"
                class="rounded border-gray-300"
              />
              Allow partial import (import valid rows even when some have errors)
            </label>
          </div>

          <div v-if="uploadError" class="text-sm text-red-600 bg-red-50 dark:bg-red-900/20 p-3 rounded-lg">
            {{ uploadError }}
          </div>

          <!-- Validation preview -->
          <div v-if="validationResult" class="p-4 rounded-lg bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700">
            <h3 class="font-semibold text-gray-900 dark:text-white mb-2">Validation Results</h3>
            <div class="grid grid-cols-3 gap-4 text-sm">
              <div>
                <span class="text-gray-500">Total Rows:</span>
                <span class="font-bold ml-1">{{ validationResult.total_rows }}</span>
              </div>
              <div>
                <span class="text-green-600">Valid:</span>
                <span class="font-bold ml-1 text-green-600">{{ validationResult.valid_rows }}</span>
              </div>
              <div>
                <span class="text-red-600">Invalid:</span>
                <span class="font-bold ml-1 text-red-600">{{ validationResult.invalid_rows }}</span>
              </div>
            </div>

            <!-- Validation errors table -->
            <div
              v-if="validationResult.validation_errors.length > 0"
              class="mt-4 max-h-60 overflow-y-auto"
            >
              <table class="w-full text-sm">
                <thead>
                  <tr class="text-left text-gray-500 dark:text-gray-400">
                    <th class="py-1">Row</th>
                    <th class="py-1">Column</th>
                    <th class="py-1">Error</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="(err, idx) in validationResult.validation_errors"
                    :key="idx"
                    class="border-t border-gray-200 dark:border-gray-700"
                  >
                    <td class="py-1 font-mono text-red-600">{{ err.row }}</td>
                    <td class="py-1">{{ err.column }}</td>
                    <td class="py-1">{{ err.message }}</td>
                  </tr>
                </tbody>
              </table>
            </div>

            <div class="mt-4 flex gap-3">
              <button
                class="btn-primary"
                :disabled="importing || validationResult.valid_rows === 0"
                @click="confirmImport"
              >
                {{ importing ? 'Importing…' : 'Confirm Import' }}
              </button>
              <button
                class="btn-secondary"
                @click="validationResult = null; uploadFile = null"
              >
                Cancel
              </button>
            </div>
          </div>

          <button
            v-if="uploadFile && !validationResult"
            class="btn-primary"
            :disabled="validating"
            @click="validateImport"
          >
            {{ validating ? 'Validating…' : 'Upload & Validate' }}
          </button>
        </div>
      </div>

      <!-- Import history -->
      <div class="card">
        <div class="p-4 border-b border-gray-200 dark:border-gray-700">
          <h3 class="font-semibold text-gray-900 dark:text-white">Import History</h3>
        </div>

        <div v-if="loadingHistory" class="flex items-center justify-center py-8">
          <div class="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"></div>
        </div>

        <table v-else-if="importHistory.length > 0" class="data-table w-full">
          <thead>
            <tr>
              <th>File</th>
              <th>Type</th>
              <th>Status</th>
              <th>Rows</th>
              <th>Valid</th>
              <th>Invalid</th>
              <th>Imported</th>
              <th>Date</th>
              <th>By</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="item in importHistory"
              :key="item.id"
              class="border-t border-gray-100 dark:border-gray-700"
            >
              <td class="px-4 py-3 text-sm font-medium">{{ item.filename }}</td>
              <td class="px-4 py-3 text-sm">
                {{ item.import_type.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase()) }}
              </td>
              <td class="px-4 py-3 text-sm">
                <span :class="['badge text-xs px-2 py-0.5 rounded-full', getImportStatusClass(item.status)]">
                  {{ formatImportStatus(item.status) }}
                </span>
              </td>
              <td class="px-4 py-3 text-sm font-mono">{{ item.total_rows }}</td>
              <td class="px-4 py-3 text-sm font-mono text-green-600">{{ item.valid_rows }}</td>
              <td class="px-4 py-3 text-sm font-mono text-red-600">{{ item.invalid_rows }}</td>
              <td class="px-4 py-3 text-sm font-mono text-blue-600">{{ item.imported_rows }}</td>
              <td class="px-4 py-3 text-sm text-gray-500">
                {{ new Date(item.created_at).toLocaleDateString() }}
              </td>
              <td class="px-4 py-3 text-sm">{{ item.imported_by ?? '—' }}</td>
            </tr>
          </tbody>
        </table>

        <div v-else class="p-8 text-center text-gray-400 text-sm">
          No import history found.
        </div>
      </div>
    </template>
  </div>
</template>
