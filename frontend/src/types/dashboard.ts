/**
 * Type definitions for the Executive Dashboard.
 */

// ---------------------------------------------------------------------------
// KPIs
// ---------------------------------------------------------------------------

export interface DashboardKPIs {
  total_turbines: number;
  total_equipment: number;
  total_spare_parts: number;
  critical_spare_parts: number;
  total_inventory_value: number;
  total_on_hand: number;
  out_of_stock: number;
  critical_shortages: number;
  procurement_requirements: number;
  repair_kits: number;
  low_stock_items: number;
}

// ---------------------------------------------------------------------------
// Turbine Readiness
// ---------------------------------------------------------------------------

export interface TurbineReadiness {
  id: string;
  tag_number: string;
  name: string;
  status: string;
  overall: number;
  mechanical: number;
  instrumentation: number;
  piping: number;
  critical_spare_readiness: number;
  critical_shortages: number;
  readiness_status: "ok" | "warning" | "at_risk" | "critical";
}

// ---------------------------------------------------------------------------
// Critical Warnings
// ---------------------------------------------------------------------------

export interface CriticalWarning {
  id: string;
  tag_number: string;
  name: string;
  critical_shortages: number;
  critical_spare_readiness: number;
}

// ---------------------------------------------------------------------------
// Chart Data
// ---------------------------------------------------------------------------

export interface ChartDataItem {
  label: string;
  value: number;
  count?: number;
}

export interface StockAvailabilityData {
  on_hand: number;
  reserved: number;
  damaged: number;
  quarantine: number;
}

export interface DashboardChartData {
  spare_parts_by_discipline: ChartDataItem[];
  criticality_distribution: ChartDataItem[];
  stock_availability: StockAvailabilityData;
  inventory_value_by_warehouse: ChartDataItem[];
  procurement_by_status: ChartDataItem[];
}

// ---------------------------------------------------------------------------
// Dashboard Response
// ---------------------------------------------------------------------------

export interface DashboardData {
  kpis: DashboardKPIs;
  turbine_readiness: TurbineReadiness[];
  critical_warnings: CriticalWarning[];
  chart_data: DashboardChartData;
}
