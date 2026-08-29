/** Types for reporting, export, and import functionality. */

export interface ReportType {
  key: string
  title: string
  category: string
}

export interface ReportListResponse {
  reports: ReportType[]
}

export interface ReportRow {
  [key: string]: string | number | boolean | null
}

export interface ReportData {
  title: string
  headers: string[]
  rows: ReportRow[]
  count: number
  summary?: Record<string, unknown>
}

export type ExportFormat = 'json' | 'csv' | 'excel'

export interface ImportError {
  row: number
  column: string
  message: string
}

export interface ImportHistory {
  id: string
  filename: string
  import_type: string
  status: string
  total_rows: number
  valid_rows: number
  invalid_rows: number
  imported_rows: number
  skipped_rows: number
  validation_errors: ImportError[]
  error_log: string[]
  created_at: string
  imported_by: string | null
}

export interface ImportValidationResponse {
  id: string
  status: string
  filename: string
  total_rows: number
  valid_rows: number
  invalid_rows: number
  validation_errors: ImportError[]
  error_log: string[]
}

export interface ImportConfirmResponse {
  id: string
  status: string
  imported_rows: number
  skipped_rows: number
}

export interface ImportHistoryResponse {
  history: ImportHistory[]
}

/** Mapping of report type keys to their categories for sidebar grouping */
export const REPORT_CATEGORIES: Record<string, { label: string; icon: string }> = {
  spare_parts: { label: 'Spare Parts', icon: '🔧' },
  inventory: { label: 'Inventory', icon: '📦' },
  warehouse: { label: 'Warehouse', icon: '🏭' },
  procurement: { label: 'Procurement', icon: '🛒' },
  assets: { label: 'Assets', icon: '⚡' },
  repair_kits: { label: 'Repair Kits', icon: '🔩' },
}
