/**
 * Core TypeScript type definitions for the application.
 *
 * Domain-specific types will live in their respective module directories.
 * These are the shared base types used across the entire frontend.
 */

// =============================================================================
// API Response Types
// =============================================================================

export interface ApiResponse<T = unknown> {
  success: boolean;
  data?: T;
  detail?: string;
  errors?: Record<string, string[]>;
}

export interface PaginatedResponse<T> {
  success: boolean;
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface PaginationParams {
  page?: number;
  page_size?: number;
  search?: string;
  ordering?: string;
  [key: string]: unknown;
}

// =============================================================================
// Auth Types
// =============================================================================

export interface User {
  id: string;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  full_name: string;
  employee_id: string | null;
  department: string;
  phone: string;
  shift: string;
  roles: Role[];
  is_active_employee: boolean;
  is_staff: boolean;
  date_joined: string;
  last_login: string | null;
}

export interface Role {
  id: string;
  name: string;
  description: string;
  is_active: boolean;
  permission_count: number;
}

export interface AuthTokens {
  access: string;
  refresh: string;
  user: User;
}

export interface LoginCredentials {
  username: string;
  password: string;
}

// =============================================================================
// Utility Types
// =============================================================================

export type LoadingState = "idle" | "loading" | "success" | "error";

export interface SelectOption {
  value: string | number;
  label: string;
  disabled?: boolean;
}

export interface TableColumn<T = Record<string, unknown>> {
  key: string;
  label: string;
  sortable?: boolean;
  align?: "left" | "center" | "right";
  width?: string;
  formatter?: (row: T) => string;
}

export interface FilterConfig {
  key: string;
  label: string;
  type: "text" | "select" | "date" | "dateRange" | "boolean";
  options?: SelectOption[];
  placeholder?: string;
}
