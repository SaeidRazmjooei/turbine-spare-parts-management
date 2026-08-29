/**
 * Type definitions for the Turbine & Equipment Management domain.
 */

// ---------------------------------------------------------------------------
// Enums
// ---------------------------------------------------------------------------

export type TurbineType = "gas" | "steam" | "hydro" | "wind" | "other";

export type TurbineStatus = "active" | "inactive" | "maintenance" | "decommissioned";

export type CriticalityLevel = 1 | 2 | 3 | 4; // Critical=1, High=2, Medium=3, Low=4

export type ShutdownImpact =
  | "immediate_shutdown"
  | "shutdown_within_hours"
  | "production_reduction"
  | "no_immediate_impact"
  | "safety_critical"
  | "environmental_critical";

// ---------------------------------------------------------------------------
// Domain models
// ---------------------------------------------------------------------------

export interface Turbine {
  id: string;
  tag_number: string;
  name: string;
  manufacturer: string;
  model: string;
  serial_number: string;
  turbine_type: TurbineType;
  rated_power: number | null;
  rated_speed: number | null;
  installation_location: string;
  commissioning_date: string | null;
  operating_hours: number;
  operating_cycles: number;
  description: string;
  status: TurbineStatus;
  systems: TurbineSystem[];
  system_count: number;
  created_at: string;
  updated_at: string;
}

export interface TurbineListItem {
  id: string;
  tag_number: string;
  name: string;
  manufacturer: string;
  model: string;
  turbine_type: TurbineType;
  status: TurbineStatus;
  system_count: number;
  operating_hours: number;
  created_at: string;
}

export interface TurbineSystem {
  id: string;
  turbine: string;
  turbine_tag: string;
  discipline: string | null;
  discipline_name: string | null;
  name: string;
  tag_number: string;
  description: string;
  criticality: CriticalityLevel;
  active: boolean;
  equipment_count: number;
  created_at: string;
  updated_at: string;
}

export interface TurbineHierarchy {
  turbine: {
    id: string;
    tag_number: string;
    name: string;
    status: TurbineStatus;
  };
  systems: HierarchySystem[];
}

export interface HierarchySystem {
  id: string;
  name: string;
  tag_number: string;
  discipline: string | null;
  criticality: CriticalityLevel;
  equipment: HierarchyEquipment[];
}

export interface HierarchyEquipment {
  id: string;
  equipment_tag: string;
  name: string;
  equipment_type: string;
  criticality: CriticalityLevel;
  active: boolean;
  components_count: number;
  children: HierarchyEquipment[];
}

export interface Equipment {
  id: string;
  system: string;
  system_name: string;
  turbine_tag: string;
  parent_equipment: string | null;
  parent_tag: string | null;
  equipment_tag: string;
  name: string;
  equipment_type: string;
  manufacturer: string;
  model: string;
  serial_number: string;
  quantity_installed: number;
  quantity_required: number;
  standby_quantity: number;
  redundancy_enabled: boolean;
  criticality: CriticalityLevel;
  shutdown_impact: ShutdownImpact;
  description: string;
  active: boolean;
  components: EquipmentComponent[];
  component_count: number;
  child_equipment_count: number;
  standby_ratio: number;
  created_at: string;
  updated_at: string;
}

export interface EquipmentListItem {
  id: string;
  system: string;
  system_name: string;
  equipment_tag: string;
  name: string;
  equipment_type: string;
  manufacturer: string;
  criticality: CriticalityLevel;
  active: boolean;
  component_count: number;
  child_count: number;
  quantity_installed: number;
}

export interface EquipmentComponent {
  id: string;
  equipment: string;
  equipment_tag: string;
  component_number: string;
  name: string;
  component_type: string;
  manufacturer: string;
  model: string;
  serial_number: string;
  quantity_installed: number;
  quantity_required: number;
  criticality: CriticalityLevel;
  shutdown_impact: ShutdownImpact;
  repairable: boolean;
  description: string;
  active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Discipline {
  id: string;
  name: string;
  code: string;
  description: string;
  active: boolean;
  created_at: string;
  updated_at: string;
}

// ---------------------------------------------------------------------------
// Form types
// ---------------------------------------------------------------------------

export interface TurbineFormData {
  tag_number: string;
  name: string;
  manufacturer: string;
  model: string;
  serial_number: string;
  turbine_type: TurbineType;
  rated_power: number | null;
  rated_speed: number | null;
  installation_location: string;
  commissioning_date: string | null;
  operating_hours: number;
  operating_cycles: number;
  description: string;
  status: TurbineStatus;
}

export interface SystemFormData {
  turbine: string;
  discipline: string | null;
  name: string;
  tag_number: string;
  description: string;
  criticality: CriticalityLevel;
  active: boolean;
}

export interface EquipmentFormData {
  system: string;
  parent_equipment: string | null;
  equipment_tag: string;
  name: string;
  equipment_type: string;
  manufacturer: string;
  model: string;
  serial_number: string;
  quantity_installed: number;
  quantity_required: number;
  standby_quantity: number;
  redundancy_enabled: boolean;
  criticality: CriticalityLevel;
  shutdown_impact: ShutdownImpact;
  description: string;
  active: boolean;
}

export interface ComponentFormData {
  equipment: string;
  component_number: string;
  name: string;
  component_type: string;
  manufacturer: string;
  model: string;
  serial_number: string;
  quantity_installed: number;
  quantity_required: number;
  criticality: CriticalityLevel;
  shutdown_impact: ShutdownImpact;
  repairable: boolean;
  description: string;
  active: boolean;
}
