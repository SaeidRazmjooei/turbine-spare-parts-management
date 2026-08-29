/**
 * Type definitions for the Spare Parts & Inventory domain.
 */

// ---------------------------------------------------------------------------
// Spare Part
// ---------------------------------------------------------------------------

export interface SparePart {
  id: string;
  part_number: string;
  description: string;
  short_description: string;
  manufacturer: string;
  oem: string;
  manufacturer_part_number: string;
  material: string;
  specification: string;
  model: string;
  unit: string;
  discipline: string | null;
  discipline_name: string | null;
  component: string | null;
  component_name: string | null;
  equipment_tag: string | null;
  system_name: string | null;
  turbine_tag: string | null;
  required_quantity: number;
  minimum_stock: number;
  maximum_stock: number;
  safety_stock: number;
  reorder_point: number;
  lead_time_days: number;
  preferred_supplier: string | null;
  unit_price: number;
  currency: string;
  criticality_level: string | null;
  criticality_name: string | null;
  shutdown_impact: string;
  safety_impact: boolean;
  production_impact: boolean;
  repairable: boolean;
  replacement_strategy: string;
  active: boolean;
  obsolete: boolean;
  discontinued: boolean;
  alternatives: SparePartAlternative[];
  alternative_count: number;
  created_at: string;
  updated_at: string;
}

export interface SparePartListItem {
  id: string;
  part_number: string;
  short_description: string;
  manufacturer: string;
  oem: string;
  unit: string;
  discipline: string | null;
  discipline_name: string | null;
  component_name: string | null;
  equipment_tag: string | null;
  criticality_level: string | null;
  criticality_name: string | null;
  repairable: boolean;
  active: boolean;
  obsolete: boolean;
  unit_price: number;
  currency: string;
  lead_time_days: number;
  created_at: string;
}

export interface SparePartAlternative {
  id: string;
  original_part: string;
  original_part_number: string;
  alternative_part: string;
  alternative_part_number: string;
  compatibility_notes: string;
  approved: boolean;
  approval_date: string | null;
  approved_by: string | null;
  approved_by_name: string | null;
  created_at: string;
  updated_at: string;
}

export interface CriticalityLevel {
  id: string;
  name: string;
  code: string;
  score: number;
  description: string;
  active: boolean;
  created_at: string;
  updated_at: string;
}

// ---------------------------------------------------------------------------
// Inventory
// ---------------------------------------------------------------------------

export interface Inventory {
  id: string;
  spare_part: string;
  spare_part_number: string;
  spare_part_description: string;
  warehouse: string;
  warehouse_name: string;
  warehouse_code: string;
  location: string | null;
  location_path: string | null;
  quantity_on_hand: number;
  reserved_quantity: number;
  damaged_quantity: number;
  quarantine_quantity: number;
  available_quantity: number;
  stock_status: StockStatus;
  last_count_date: string | null;
  created_at: string;
  updated_at: string;
}

export interface InventoryListItem {
  id: string;
  spare_part: string;
  spare_part_number: string;
  warehouse: string;
  warehouse_code: string;
  quantity_on_hand: number;
  reserved_quantity: number;
  damaged_quantity: number;
  quarantine_quantity: number;
  available_quantity: number;
  last_count_date: string | null;
}

export interface StockStatus {
  required_quantity: number;
  available_quantity: number;
  shortage: number;
  status: "fully_available" | "partially_available" | "out_of_stock" | "critical_shortage" | "no_requirement";
}

// ---------------------------------------------------------------------------
// Inventory Transactions
// ---------------------------------------------------------------------------

export interface InventoryTransaction {
  id: string;
  inventory: string;
  spare_part_number: string;
  warehouse_code: string;
  transaction_type: TransactionType;
  quantity: number;
  reference_number: string;
  notes: string;
  created_by: string | null;
  created_by_name: string | null;
  created_at: string;
}

export type TransactionType =
  | "RECEIPT"
  | "ISSUE"
  | "RESERVATION"
  | "RELEASE"
  | "TRANSFER"
  | "RETURN"
  | "ADJUSTMENT"
  | "DAMAGE"
  | "QUARANTINE";

// ---------------------------------------------------------------------------
// Stock Operation Input Types
// ---------------------------------------------------------------------------

export interface StockOperationInput {
  quantity: number;
  reference_number?: string;
  notes?: string;
}

export interface TransferStockInput extends StockOperationInput {
  to_inventory: string;
}

export interface AdjustStockInput {
  new_quantity: number;
  reference_number?: string;
  notes?: string;
}

// ---------------------------------------------------------------------------
// Form Types
// ---------------------------------------------------------------------------

export interface SparePartFormData {
  part_number: string;
  description: string;
  short_description: string;
  manufacturer: string;
  oem: string;
  manufacturer_part_number: string;
  material: string;
  specification: string;
  model: string;
  unit: string;
  discipline: string | null;
  component: string | null;
  required_quantity: number;
  minimum_stock: number;
  maximum_stock: number;
  safety_stock: number;
  reorder_point: number;
  lead_time_days: number;
  preferred_supplier: string | null;
  unit_price: number;
  currency: string;
  criticality_level: string | null;
  shutdown_impact: string;
  safety_impact: boolean;
  production_impact: boolean;
  repairable: boolean;
  replacement_strategy: string;
  active: boolean;
}
