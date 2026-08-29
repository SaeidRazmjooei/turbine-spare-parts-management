/**
 * Repair Kits, Procurement & Suppliers API service.
 */
import apiClient from "@/services/api";
import type {
  RepairKit, RepairKitListItem, KitAvailabilityResult,
} from "@/types/procurement";
import type {
  ProcurementRequest, ProcurementRequestListItem, ProcurementDashboard,
} from "@/types/procurement";
import type {
  Supplier, SupplierListItem,
} from "@/types/procurement";
import type { PaginatedResponse, PaginationParams } from "@/types";

// =============================================================================
// Repair Kits
// =============================================================================

export const repairKitsApi = {
  list(params?: PaginationParams): Promise<PaginatedResponse<RepairKitListItem>> {
    return apiClient.get("/repair-kits/", { params }).then((r) => r.data);
  },
  get(id: string): Promise<RepairKit> {
    return apiClient.get(`/repair-kits/${id}/`).then((r) => r.data);
  },
  create(data: Record<string, unknown>): Promise<RepairKit> {
    return apiClient.post("/repair-kits/", data).then((r) => r.data);
  },
  update(id: string, data: Record<string, unknown>): Promise<RepairKit> {
    return apiClient.patch(`/repair-kits/${id}/`, data).then((r) => r.data);
  },
  delete(id: string): Promise<void> {
    return apiClient.delete(`/repair-kits/${id}/`).then(() => undefined);
  },
  availability(id: string, warehouseId?: string): Promise<KitAvailabilityResult> {
    if (warehouseId) {
      return apiClient.post(`/repair-kits/${id}/availability/`, { warehouse_id: warehouseId }).then((r) => r.data);
    }
    return apiClient.get(`/repair-kits/${id}/availability/`).then((r) => r.data);
  },
  shortages(id: string) {
    return apiClient.get(`/repair-kits/${id}/shortages/`).then((r) => r.data);
  },
  addItem(kitId: string, sparePartId: string, quantity: number) {
    return apiClient.post(`/repair-kits/${kitId}/add-item/`, { spare_part: sparePartId, required_quantity: quantity }).then((r) => r.data);
  },
  removeItem(kitId: string, sparePartId: string) {
    return apiClient.post(`/repair-kits/${kitId}/remove-item/`, { spare_part: sparePartId }).then((r) => r.data);
  },
};

// =============================================================================
// Procurement
// =============================================================================

export const procurementApi = {
  list(params?: PaginationParams): Promise<PaginatedResponse<ProcurementRequestListItem>> {
    return apiClient.get("/procurement/", { params }).then((r) => r.data);
  },
  get(id: string): Promise<ProcurementRequest> {
    return apiClient.get(`/procurement/${id}/`).then((r) => r.data);
  },
  create(data: Record<string, unknown>): Promise<ProcurementRequest> {
    return apiClient.post("/procurement/", data).then((r) => r.data);
  },
  update(id: string, data: Record<string, unknown>): Promise<ProcurementRequest> {
    return apiClient.patch(`/procurement/${id}/`, data).then((r) => r.data);
  },
  delete(id: string): Promise<void> {
    return apiClient.delete(`/procurement/${id}/`).then(() => undefined);
  },
  transition(id: string, newStatus: string, notes?: string) {
    return apiClient.post(`/procurement/${id}/transition/`, { status: newStatus, notes: notes ?? "" }).then((r) => r.data);
  },
  dashboard(): Promise<ProcurementDashboard> {
    return apiClient.get("/procurement/dashboard/").then((r) => r.data);
  },
  criticalParts() {
    return apiClient.get("/procurement/critical-parts/").then((r) => r.data);
  },
};

// =============================================================================
// Suppliers
// =============================================================================

export const suppliersApi = {
  list(params?: PaginationParams): Promise<PaginatedResponse<SupplierListItem>> {
    return apiClient.get("/suppliers/", { params }).then((r) => r.data);
  },
  get(id: string): Promise<Supplier> {
    return apiClient.get(`/suppliers/${id}/`).then((r) => r.data);
  },
  create(data: Record<string, unknown>): Promise<Supplier> {
    return apiClient.post("/suppliers/", data).then((r) => r.data);
  },
  update(id: string, data: Record<string, unknown>): Promise<Supplier> {
    return apiClient.patch(`/suppliers/${id}/`, data).then((r) => r.data);
  },
  delete(id: string): Promise<void> {
    return apiClient.delete(`/suppliers/${id}/`).then(() => undefined);
  },
};
