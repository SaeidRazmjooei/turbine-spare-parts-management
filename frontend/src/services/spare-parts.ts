/**
 * Spare Parts & Inventory API service.
 *
 * Wraps all backend REST endpoints for spare parts, inventory,
 * and stock operations.
 */
import apiClient from "@/services/api";
import type {
  SparePart,
  SparePartListItem,
  SparePartAlternative,
  CriticalityLevel,
  Inventory,
  InventoryListItem,
  InventoryTransaction,
  StockOperationInput,
  TransferStockInput,
  AdjustStockInput,
  SparePartFormData,
} from "@/types/spare-parts";
import type { PaginatedResponse, PaginationParams } from "@/types";

// =============================================================================
// Spare Parts
// =============================================================================

export const sparePartsApi = {
  list(params?: PaginationParams): Promise<PaginatedResponse<SparePartListItem>> {
    return apiClient.get("/spare-parts/", { params }).then((r) => r.data);
  },

  get(id: string): Promise<SparePart> {
    return apiClient.get(`/spare-parts/${id}/`).then((r) => r.data);
  },

  create(data: SparePartFormData): Promise<SparePart> {
    return apiClient.post("/spare-parts/", data).then((r) => r.data);
  },

  update(id: string, data: Partial<SparePartFormData>): Promise<SparePart> {
    return apiClient.patch(`/spare-parts/${id}/`, data).then((r) => r.data);
  },

  delete(id: string): Promise<void> {
    return apiClient.delete(`/spare-parts/${id}/`).then(() => undefined);
  },

  hierarchy(id: string) {
    return apiClient.get(`/spare-parts/${id}/hierarchy/`).then((r) => r.data);
  },

  alternatives(id: string): Promise<SparePartAlternative[]> {
    return apiClient.get(`/spare-parts/${id}/alternatives/`).then((r) => r.data);
  },

  deactivate(id: string): Promise<SparePart> {
    return apiClient.post(`/spare-parts/${id}/deactivate/`).then((r) => r.data);
  },

  markObsolete(id: string): Promise<SparePart> {
    return apiClient.post(`/spare-parts/${id}/mark-obsolete/`).then((r) => r.data);
  },
};

// =============================================================================
// Criticality Levels
// =============================================================================

export const criticalityLevelsApi = {
  list(): Promise<CriticalityLevel[]> {
    return apiClient.get("/spare-parts/criticality-levels/").then((r) => r.data);
  },
};

// =============================================================================
// Inventory
// =============================================================================

export const inventoryApi = {
  list(params?: PaginationParams): Promise<PaginatedResponse<InventoryListItem>> {
    return apiClient.get("/inventory/", { params }).then((r) => r.data);
  },

  get(id: string): Promise<Inventory> {
    return apiClient.get(`/inventory/${id}/`).then((r) => r.data);
  },

  create(data: Record<string, unknown>): Promise<Inventory> {
    return apiClient.post("/inventory/", data).then((r) => r.data);
  },

  history(id: string, params?: PaginationParams): Promise<PaginatedResponse<InventoryTransaction>> {
    return apiClient.get(`/inventory/${id}/history/`, { params }).then((r) => r.data);
  },

  stockStatus(id: string) {
    return apiClient.get(`/inventory/${id}/stock-status/`).then((r) => r.data);
  },

  // Stock operations
  receive(id: string, data: StockOperationInput): Promise<Inventory> {
    return apiClient.post(`/inventory/${id}/receive/`, data).then((r) => r.data);
  },

  issue(id: string, data: StockOperationInput): Promise<Inventory> {
    return apiClient.post(`/inventory/${id}/issue/`, data).then((r) => r.data);
  },

  reserve(id: string, data: StockOperationInput): Promise<Inventory> {
    return apiClient.post(`/inventory/${id}/reserve/`, data).then((r) => r.data);
  },

  release(id: string, data: StockOperationInput): Promise<Inventory> {
    return apiClient.post(`/inventory/${id}/release/`, data).then((r) => r.data);
  },

  transfer(id: string, data: TransferStockInput): Promise<{ from_inventory: Inventory; to_inventory: Inventory }> {
    return apiClient.post(`/inventory/${id}/transfer/`, data).then((r) => r.data);
  },

  returnStock(id: string, data: StockOperationInput): Promise<Inventory> {
    return apiClient.post(`/inventory/${id}/return/`, data).then((r) => r.data);
  },

  adjust(id: string, data: AdjustStockInput): Promise<Inventory> {
    return apiClient.post(`/inventory/${id}/adjust/`, data).then((r) => r.data);
  },

  damage(id: string, data: StockOperationInput): Promise<Inventory> {
    return apiClient.post(`/inventory/${id}/damage/`, data).then((r) => r.data);
  },

  quarantine(id: string, data: StockOperationInput): Promise<Inventory> {
    return apiClient.post(`/inventory/${id}/quarantine/`, data).then((r) => r.data);
  },
};

// =============================================================================
// Transactions (read-only)
// =============================================================================

export const transactionsApi = {
  list(params?: PaginationParams): Promise<PaginatedResponse<InventoryTransaction>> {
    return apiClient.get("/inventory/transactions/", { params }).then((r) => r.data);
  },
};
