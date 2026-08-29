/**
 * Type definitions for Repair Kits, Procurement, and Suppliers.
 */

// ---------------------------------------------------------------------------
// Repair Kits
// ---------------------------------------------------------------------------

export type KitType = "repair" | "overhaul" | "maintenance" | "consumable";

export interface RepairKit {
  id: string;
  name: string;
  part_number: string;
  description: string;
  kit_type: KitType;
  equipment: string | null;
  component: string | null;
  active: boolean;
  kit_items: RepairKitItem[];
  item_count: number;
  total_parts_required: number;
  created_at: string;
  updated_at: string;
}

export interface RepairKitListItem {
  id: string;
  name: string;
  part_number: string;
  kit_type: KitType;
  active: boolean;
  item_count: number;
  created_at: string;
}

export interface RepairKitItem {
  id: string;
  repair_kit: string;
  spare_part: string;
  spare_part_number: string;
  required_quantity: number;
  created_at: string;
  updated_at: string;
}

export interface KitItemAvailability {
  spare_part_id: string;
  spare_part_number: string;
  spare_part_description: string;
  required_quantity: number;
  available_quantity: number;
  shortage: number;
  status: string;
}

export interface KitAvailabilityResult {
  kit_id: string;
  kit_part_number: string;
  kit_name: string;
  kit_type: string;
  status: string;
  is_available: boolean;
  items: KitItemAvailability[];
  shortages: KitItemAvailability[];
  warehouses_checked: string[];
  total_parts_required: number;
  total_parts_available: number;
  total_shortage: number;
}

// ---------------------------------------------------------------------------
// Procurement
// ---------------------------------------------------------------------------

export type ProcurementStatus =
  | "draft"
  | "pending_approval"
  | "approved"
  | "rejected"
  | "ordered"
  | "partially_received"
  | "completed"
  | "cancelled";

export type ProcurementPriorityLevel = 1 | 2 | 3 | 4 | 5;

export interface ProcurementRequest {
  id: string;
  request_number: string;
  title: string;
  description: string;
  status: ProcurementStatus;
  priority: ProcurementPriorityLevel;
  requested_by: string | null;
  requested_by_name: string | null;
  approved_by: string | null;
  approval_date: string | null;
  total_estimated_cost: number;
  currency: string;
  justification: string;
  turbine: string | null;
  needed_by_date: string | null;
  total_shortage: number;
  total_quantity_required: number;
  total_quantity_on_hand: number;
  item_count: number;
  allowed_transitions: string[];
  items: ProcurementRequestItem[];
  created_at: string;
  updated_at: string;
}

export interface ProcurementRequestListItem {
  id: string;
  request_number: string;
  title: string;
  status: ProcurementStatus;
  priority: ProcurementPriorityLevel;
  total_estimated_cost: number;
  currency: string;
  total_shortage: number;
  needed_by_date: string | null;
  item_count: number;
  created_at: string;
}

export interface ProcurementRequestItem {
  id: string;
  procurement_request: string;
  spare_part: string;
  spare_part_number: string;
  quantity_required: number;
  quantity_on_hand: number;
  quantity_requested: number;
  unit_price: number;
  estimated_total: number;
  supplier: string | null;
  lead_time_days: number;
  currency: string;
  priority: ProcurementPriorityLevel;
  shortage: number;
  notes: string;
  created_at: string;
  updated_at: string;
}

export interface ProcurementDashboard {
  total_requests: number;
  draft_count: number;
  pending_count: number;
  approved_count: number;
  ordered_count: number;
  completed_count: number;
  cancelled_count: number;
  critical_procurement_count: number;
  overdue_count: number;
  long_lead_time_count: number;
  out_of_stock_critical_count: number;
  total_estimated_value: number;
  items_with_shortage: number;
  total_shortage_value: number;
}

// ---------------------------------------------------------------------------
// Suppliers
// ---------------------------------------------------------------------------

export interface Supplier {
  id: string;
  name: string;
  code: string;
  contact_person: string;
  email: string;
  phone: string;
  address: string;
  city: string;
  country: string;
  website: string;
  rating: number;
  lead_time_days: number;
  payment_terms: string;
  notes: string;
  active: boolean;
  parts: SupplierPart[];
  parts_count: number;
  created_at: string;
  updated_at: string;
}

export interface SupplierListItem {
  id: string;
  name: string;
  code: string;
  city: string;
  country: string;
  rating: number;
  lead_time_days: number;
  active: boolean;
  parts_count: number;
  created_at: string;
}

export interface SupplierPart {
  id: string;
  supplier: string;
  supplier_code: string;
  spare_part: string;
  spare_part_number: string;
  supplier_part_number: string;
  lead_time_days: number;
  unit_price: number;
  currency: string;
  minimum_order_quantity: number;
  preferred: boolean;
  active: boolean;
  created_at: string;
  updated_at: string;
}
