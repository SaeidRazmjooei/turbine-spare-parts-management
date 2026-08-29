/**
 * Turbine & Equipment API service.
 *
 * Wraps all backend REST endpoints for the asset hierarchy:
 * Turbine → System → Equipment → Component
 */
import apiClient from "@/services/api";
import type {
  Turbine,
  TurbineListItem,
  TurbineSystem,
  TurbineHierarchy,
  Equipment,
  EquipmentListItem,
  EquipmentComponent,
  Discipline,
  TurbineFormData,
  SystemFormData,
  EquipmentFormData,
  ComponentFormData,
} from "@/types/turbines";
import type { PaginatedResponse, PaginationParams } from "@/types";

// =============================================================================
// Turbines
// =============================================================================

export const turbinesApi = {
  list(params?: PaginationParams): Promise<PaginatedResponse<TurbineListItem>> {
    return apiClient.get("/turbines/", { params }).then((r) => r.data);
  },

  get(id: string): Promise<Turbine> {
    return apiClient.get(`/turbines/${id}/`).then((r) => r.data);
  },

  create(data: TurbineFormData): Promise<Turbine> {
    return apiClient.post("/turbines/", data).then((r) => r.data);
  },

  update(id: string, data: Partial<TurbineFormData>): Promise<Turbine> {
    return apiClient.patch(`/turbines/${id}/`, data).then((r) => r.data);
  },

  delete(id: string): Promise<void> {
    return apiClient.delete(`/turbines/${id}/`).then(() => undefined);
  },

  hierarchy(id: string): Promise<TurbineHierarchy> {
    return apiClient.get(`/turbines/${id}/hierarchy/`).then((r) => r.data);
  },

  systems(id: string): Promise<TurbineSystem[]> {
    return apiClient.get(`/turbines/${id}/systems/`).then((r) => r.data);
  },
};

// =============================================================================
// Systems
// =============================================================================

export const systemsApi = {
  list(params?: PaginationParams): Promise<PaginatedResponse<TurbineSystem>> {
    return apiClient.get("/turbines/systems/", { params }).then((r) => r.data);
  },

  get(id: string): Promise<TurbineSystem> {
    return apiClient.get(`/turbines/systems/${id}/`).then((r) => r.data);
  },

  create(data: SystemFormData): Promise<TurbineSystem> {
    return apiClient.post("/turbines/systems/", data).then((r) => r.data);
  },

  update(id: string, data: Partial<SystemFormData>): Promise<TurbineSystem> {
    return apiClient.patch(`/turbines/systems/${id}/`, data).then((r) => r.data);
  },

  delete(id: string): Promise<void> {
    return apiClient.delete(`/turbines/systems/${id}/`).then(() => undefined);
  },

  equipment(systemId: string): Promise<EquipmentListItem[]> {
    return apiClient.get(`/turbines/systems/${systemId}/equipment/`).then((r) => r.data);
  },
};

// =============================================================================
// Equipment
// =============================================================================

export const equipmentApi = {
  list(params?: PaginationParams): Promise<PaginatedResponse<EquipmentListItem>> {
    return apiClient.get("/equipment/", { params }).then((r) => r.data);
  },

  get(id: string): Promise<Equipment> {
    return apiClient.get(`/equipment/${id}/`).then((r) => r.data);
  },

  create(data: EquipmentFormData): Promise<Equipment> {
    return apiClient.post("/equipment/", data).then((r) => r.data);
  },

  update(id: string, data: Partial<EquipmentFormData>): Promise<Equipment> {
    return apiClient.patch(`/equipment/${id}/`, data).then((r) => r.data);
  },

  delete(id: string): Promise<void> {
    return apiClient.delete(`/equipment/${id}/`).then(() => undefined);
  },
};

// =============================================================================
// Components
// =============================================================================

export const componentsApi = {
  list(params?: PaginationParams): Promise<PaginatedResponse<EquipmentComponent>> {
    return apiClient.get("/equipment/components/", { params }).then((r) => r.data);
  },

  get(id: string): Promise<EquipmentComponent> {
    return apiClient.get(`/equipment/components/${id}/`).then((r) => r.data);
  },

  create(data: ComponentFormData): Promise<EquipmentComponent> {
    return apiClient.post("/equipment/components/", data).then((r) => r.data);
  },

  update(id: string, data: Partial<ComponentFormData>): Promise<EquipmentComponent> {
    return apiClient.patch(`/equipment/components/${id}/`, data).then((r) => r.data);
  },

  delete(id: string): Promise<void> {
    return apiClient.delete(`/equipment/components/${id}/`).then(() => undefined);
  },
};

// =============================================================================
// Disciplines
// =============================================================================

export const disciplinesApi = {
  list(): Promise<Discipline[]> {
    return apiClient.get("/turbines/disciplines/").then((r) => r.data);
  },
};
