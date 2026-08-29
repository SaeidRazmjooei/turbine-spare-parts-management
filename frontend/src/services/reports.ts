/** API service for reports, export, and import. */
import api from './api'
import type {
  ReportListResponse,
  ReportData,
  ExportFormat,
  ImportValidationResponse,
  ImportConfirmResponse,
  ImportHistoryResponse,
} from '@/types/reports'

export const reportsApi = {
  /** List all available report types */
  listReports() {
    return api.get<ReportListResponse>('/reports/list/')
  },

  /** Generate a report by type, returning JSON data */
  generateReport(reportType: string, filters?: Record<string, string>) {
    const params = new URLSearchParams({ type: reportType })
    if (filters) {
      for (const [k, v] of Object.entries(filters)) {
        if (v) params.set(k, v)
      }
    }
    return api.get<ReportData>(`/reports/generate/?${params.toString()}`)
  },

  /** Export a report as CSV or Excel — returns a Blob */
  async exportReport(reportType: string, format: ExportFormat, filters?: Record<string, string>) {
    const params = new URLSearchParams({ type: reportType, format })
    if (filters) {
      for (const [k, v] of Object.entries(filters)) {
        if (v) params.set(k, v)
      }
    }
    const response = await api.get(`/reports/generate/?${params.toString()}`, {
      responseType: 'blob',
    })
    return response.data as Blob
  },

  /** Get dashboard data */
  getDashboard() {
    return api.get('/reports/dashboard/')
  },

  /** Get dashboard data (alias for clarity) */
  getDashboardData() {
    return api.get('/reports/dashboard/')
  },
}

export const importApi = {
  /** Upload and validate a spare parts Excel file */
  validateSpareParts(file: File) {
    const formData = new FormData()
    formData.append('file', file)
    return api.post<ImportValidationResponse>('/reports/import/spare-parts/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  /** Confirm and execute a validated import */
  confirmImport(historyId: string, allowPartial = false) {
    return api.post<ImportConfirmResponse>('/reports/import/confirm/', {
      history_id: historyId,
      allow_partial: allowPartial,
    })
  },

  /** Get import history */
  getHistory(importType?: string) {
    const params = importType ? `?type=${importType}` : ''
    return api.get<ImportHistoryResponse>(`/reports/import/history/${params}`)
  },
}
