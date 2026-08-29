/**
 * Global search types.
 */

export interface SearchResultItem {
  type: "turbine" | "system" | "equipment" | "component" | "spare_part" | "supplier" | "warehouse" | "procurement";
  id: string;
  title: string;
  subtitle: string;
  detail: string;
  url: string;
  status: string;
}

export interface GlobalSearchResults {
  turbines: SearchResultItem[];
  systems: SearchResultItem[];
  equipment: SearchResultItem[];
  components: SearchResultItem[];
  spare_parts: SearchResultItem[];
  suppliers: SearchResultItem[];
  warehouses: SearchResultItem[];
  procurement: SearchResultItem[];
}

export interface GlobalSearchResponse {
  query: string;
  total_count: number;
  results: GlobalSearchResults;
}

export interface SearchGroup {
  key: string;
  label: string;
  icon: string;
  items: SearchResultItem[];
}

/** Advanced filter definition */
export interface FilterField {
  key: string;
  label: string;
  type: "text" | "select" | "number" | "date" | "boolean";
  options?: Array<{ value: string; label: string }>;
  placeholder?: string;
}

export interface ActiveFilter {
  field: string;
  operator: string;
  value: string;
}
