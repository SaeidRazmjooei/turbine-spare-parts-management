/**
 * Notification and Audit Log types.
 */

// ---------------------------------------------------------------------------
// Notifications
// ---------------------------------------------------------------------------

export interface Notification {
  id: string;
  user: number;
  title: string;
  message: string;
  notification_type: "info" | "warning" | "error" | "task";
  category: "stock" | "procurement" | "maintenance" | "risk" | "system" | "inventory";
  priority: "low" | "medium" | "high" | "critical";
  link_url: string;
  related_object_type: string;
  related_object_id: string;
  is_read: boolean;
  read_at: string | null;
  created_at: string;
}

// ---------------------------------------------------------------------------
// Audit Logs
// ---------------------------------------------------------------------------

export interface AuditLog {
  id: string;
  user: number | null;
  user_display: string | null;
  action: "create" | "update" | "delete" | "view" | "export" | "approve" | "reject";
  content_type: number | null;
  object_id: number | null;
  object_repr: string;
  changes: Record<string, unknown>;
  ip_address: string | null;
  timestamp: string;
}

// ---------------------------------------------------------------------------
// Paginated response
// ---------------------------------------------------------------------------

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}
