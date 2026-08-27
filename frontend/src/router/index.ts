/**
 * Vue Router configuration.
 *
 * Routes are organized by feature module. Auth-protected routes use the
 * requiresAuth meta field, checked by the beforeEach navigation guard.
 */
import { createRouter, createWebHistory, type RouteRecordRaw } from "vue-router";

import { useAuthStore } from "@/stores/auth";

// ---------------------------------------------------------------------------
// Route definitions
// ---------------------------------------------------------------------------

const routes: RouteRecordRaw[] = [
  // ── Public ──────────────────────────────────────────────────────────────
  {
    path: "/",
    name: "home",
    component: () => import("@/views/auth/LoginView.vue"),
    meta: { layout: "blank", requiresAuth: false },
  },
  {
    path: "/login",
    name: "login",
    component: () => import("@/views/auth/LoginView.vue"),
    meta: { layout: "blank", requiresAuth: false },
  },

  // ── Authenticated (default layout) ──────────────────────────────────────
  {
    path: "/dashboard",
    name: "dashboard",
    component: () => import("@/views/dashboard/DashboardView.vue"),
    meta: { requiresAuth: true, title: "Dashboard" },
  },

  // Turbines
  {
    path: "/turbines",
    name: "turbines",
    component: () => import("@/views/turbines/TurbineListView.vue"),
    meta: { requiresAuth: true, title: "Turbines" },
  },
  {
    path: "/turbines/:id",
    name: "turbine-detail",
    component: () => import("@/views/turbines/TurbineDetailView.vue"),
    meta: { requiresAuth: true, title: "Turbine Detail" },
  },

  // Equipment
  {
    path: "/equipment",
    name: "equipment",
    component: () => import("@/views/equipment/EquipmentListView.vue"),
    meta: { requiresAuth: true, title: "Equipment" },
  },

  // Spare Parts
  {
    path: "/spare-parts",
    name: "spare-parts",
    component: () => import("@/views/spare_parts/SparePartListView.vue"),
    meta: { requiresAuth: true, title: "Spare Parts" },
  },

  // Inventory
  {
    path: "/inventory",
    name: "inventory",
    component: () => import("@/views/inventory/InventoryListView.vue"),
    meta: { requiresAuth: true, title: "Inventory" },
  },

  // Warehouses
  {
    path: "/warehouses",
    name: "warehouses",
    component: () => import("@/views/warehouses/WarehouseListView.vue"),
    meta: { requiresAuth: true, title: "Warehouses" },
  },

  // Repair Kits
  {
    path: "/repair-kits",
    name: "repair-kits",
    component: () => import("@/views/repair_kits/RepairKitListView.vue"),
    meta: { requiresAuth: true, title: "Repair Kits" },
  },

  // Procurement
  {
    path: "/procurement",
    name: "procurement",
    component: () => import("@/views/procurement/ProcurementListView.vue"),
    meta: { requiresAuth: true, title: "Procurement" },
  },

  // Suppliers
  {
    path: "/suppliers",
    name: "suppliers",
    component: () => import("@/views/suppliers/SupplierListView.vue"),
    meta: { requiresAuth: true, title: "Suppliers" },
  },

  // Reports
  {
    path: "/reports",
    name: "reports",
    component: () => import("@/views/reports/ReportsView.vue"),
    meta: { requiresAuth: true, title: "Reports" },
  },

  // Administration
  {
    path: "/admin/users",
    name: "admin-users",
    component: () => import("@/views/admin/UserManagementView.vue"),
    meta: { requiresAuth: true, requiresAdmin: true, title: "User Management" },
  },
  {
    path: "/admin/roles",
    name: "admin-roles",
    component: () => import("@/views/admin/RoleManagementView.vue"),
    meta: { requiresAuth: true, requiresAdmin: true, title: "Role Management" },
  },

  // ── Catch-all ───────────────────────────────────────────────────────────
  {
    path: "/:pathMatch(.*)*",
    name: "not-found",
    redirect: "/dashboard",
  },
];

// ---------------------------------------------------------------------------
// Router instance
// ---------------------------------------------------------------------------

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});

// ---------------------------------------------------------------------------
// Navigation guards
// ---------------------------------------------------------------------------

router.beforeEach((to, _from, next) => {
  const authStore = useAuthStore();

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next({ name: "login", query: { redirect: to.fullPath } });
  } else if (to.meta.requiresAdmin && !authStore.user?.is_staff) {
    next({ name: "dashboard" });
  } else if (to.name === "login" && authStore.isAuthenticated) {
    next({ name: "dashboard" });
  } else {
    next();
  }
});

export default router;
