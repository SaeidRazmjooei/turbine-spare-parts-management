<script setup lang="ts">
import { useAppStore } from "@/stores/app";
import { useAuthStore } from "@/stores/auth";
import { useRoute, useRouter } from "vue-router";
import { computed } from "vue";
import ThemeToggle from "@/components/ui/ThemeToggle.vue";
import NotificationCenter from "@/components/NotificationCenter.vue";
import GlobalSearch from "@/components/GlobalSearch.vue";

const appStore = useAppStore();
const authStore = useAuthStore();
const route = useRoute();
const router = useRouter();

// --- Sidebar sections ---
interface NavItem {
  name: string;
  route: string;
  icon: string;
}

interface NavSection {
  title?: string;
  items: NavItem[];
}

const navigationSections: NavSection[] = [
  {
    items: [{ name: "Dashboard", route: "dashboard", icon: "📊" }],
  },
  {
    title: "Assets",
    items: [
      { name: "Turbines", route: "turbines", icon: "🌀" },
      { name: "Systems", route: "turbine-systems", icon: "🔗" },
      { name: "Equipment", route: "equipment", icon: "⚙️" },
      { name: "Components", route: "components", icon: "🔩" },
    ],
  },
  {
    title: "Spare Parts",
    items: [
      { name: "Spare Parts", route: "spare-parts", icon: "🔧" },
      { name: "Critical Spares", route: "critical-spares", icon: "🔴" },
      { name: "Repair Kits", route: "repair-kits", icon: "🛠️" },
    ],
  },
  {
    title: "Inventory",
    items: [
      { name: "Warehouses", route: "warehouses", icon: "🏭" },
      { name: "Stock", route: "inventory", icon: "📦" },
      { name: "Transactions", route: "inventory-transactions", icon: "📜" },
    ],
  },
  {
    title: "Procurement",
    items: [
      { name: "Requests", route: "procurement", icon: "📋" },
      { name: "Suppliers", route: "suppliers", icon: "🤝" },
    ],
  },
  {
    items: [
      { name: "Reports", route: "reports", icon: "📈" },
    ],
  },
  {
    title: "Administration",
    items: [
      { name: "Users", route: "admin-users", icon: "👥" },
      { name: "Roles", route: "admin-roles", icon: "🔐" },
      { name: "Settings", route: "admin-settings", icon: "⚙️" },
      { name: "Audit Logs", route: "admin-audit-logs", icon: "📝" },
    ],
  },
];

// --- Breadcrumbs ---
const breadcrumbs = computed(() => {
  const matched = route.matched.filter((r) => r.meta?.title);
  return matched.map((r) => ({
    label: (r.meta.title as string) ?? "",
    to: r.path,
  }));
});

// --- Logout ---
async function handleLogout(): Promise<void> {
  await authStore.logout();
  router.push("/login");
}
</script>

<template>
  <div class="flex h-screen overflow-hidden bg-[var(--color-background)]">
    <!-- Mobile overlay -->
    <div
      v-if="appStore.sidebarMobileOpen"
      class="fixed inset-0 z-30 bg-black/50 lg:hidden"
      @click="appStore.closeMobileSidebar"
    />

    <!-- Sidebar -->
    <aside
      :class="[
        'fixed inset-y-0 left-0 z-40 flex flex-col border-r border-[var(--color-sidebar-border)]',
        'bg-[var(--color-sidebar)] transition-all duration-200',
        appStore.sidebarCollapsed ? 'w-16' : 'w-64',
        appStore.sidebarMobileOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0',
      ]"
    >
      <!-- Logo -->
      <div class="flex h-16 items-center border-b border-[var(--color-sidebar-border)] px-4">
        <div class="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-600">
          <span class="text-sm font-bold text-white">T</span>
        </div>
        <div v-if="!appStore.sidebarCollapsed" class="ml-3 overflow-hidden">
          <p class="text-sm font-bold text-[var(--color-sidebar-foreground)]">Turbine</p>
          <p class="text-[10px] text-[var(--color-muted)]">Spare Parts & Inventory</p>
        </div>
      </div>

      <!-- Navigation -->
      <nav class="flex-1 overflow-y-auto px-2 py-3">
        <template v-for="section in navigationSections" :key="section.title ?? section.items[0]?.route ?? 'root'">
          <p
            v-if="section.title && !appStore.sidebarCollapsed"
            class="sidebar-section-title"
          >
            {{ section.title }}
          </p>
          <ul class="mt-0.5 space-y-0.5">
            <li v-for="item in section.items" :key="item.route">
              <router-link
                :to="{ name: item.route }"
                class="sidebar-link"
                :title="appStore.sidebarCollapsed ? item.name : undefined"
                @click="appStore.closeMobileSidebar"
              >
                <span class="flex h-5 w-5 items-center justify-center text-base">{{ item.icon }}</span>
                <span v-if="!appStore.sidebarCollapsed" class="truncate">{{ item.name }}</span>
              </router-link>
            </li>
          </ul>
        </template>
      </nav>

      <!-- Collapse toggle (desktop) -->
      <button
        class="hidden items-center justify-center border-t border-[var(--color-sidebar-border)] py-3 text-[var(--color-muted)] hover:bg-[var(--color-sidebar-active)] hover:text-[var(--color-sidebar-active-text)] lg:flex"
        @click="appStore.toggleSidebar"
      >
        <svg
          :class="['h-4 w-4 transition-transform', appStore.sidebarCollapsed ? 'rotate-180' : '']"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
        >
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 19l-7-7 7-7m8 14l-7-7 7-7" />
        </svg>
      </button>
    </aside>

    <!-- Main content -->
    <div :class="['flex flex-1 flex-col overflow-hidden transition-all duration-200', appStore.sidebarCollapsed ? 'lg:ml-16' : 'lg:ml-64']">
      <!-- Top bar -->
      <header class="flex h-16 items-center justify-between border-b border-[var(--color-border)] bg-[var(--color-header)] px-4 lg:px-6">
        <div class="flex items-center gap-4">
          <!-- Mobile menu toggle -->
          <button class="btn-icon btn-ghost lg:hidden" @click="appStore.toggleMobileSidebar">
            <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </button>
          <!-- Global search -->
          <GlobalSearch />

          <!-- Desktop sidebar toggle (hidden when sidebar shows it) -->
          <button class="btn-icon btn-ghost hidden lg:flex" @click="appStore.toggleSidebar">
            <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </button>

          <!-- Breadcrumbs -->
          <Breadcrumb v-if="breadcrumbs.length > 0" :items="breadcrumbs" />
        </div>

        <div class="flex items-center gap-2">
          <!-- Notifications -->
          <NotificationCenter />

          <!-- Theme toggle -->
          <ThemeToggle />

          <!-- User menu -->
          <div class="flex items-center gap-2 pl-2 border-l border-[var(--color-border)]">
            <div class="flex h-8 w-8 items-center justify-center rounded-full bg-primary-100 text-sm font-bold text-primary-700 dark:bg-primary-900/50 dark:text-primary-300">
              {{ authStore.fullName?.charAt(0) || "U" }}
            </div>
            <div class="hidden sm:block">
              <p class="text-sm font-medium text-[var(--color-foreground)]">{{ authStore.fullName }}</p>
              <p class="text-xs text-[var(--color-muted)]">{{ authStore.user?.department }}</p>
            </div>
            <button class="btn-icon btn-ghost" title="Logout" @click="handleLogout">
              <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
              </svg>
            </button>
          </div>
        </div>
      </header>

      <!-- Page content -->
      <main class="flex-1 overflow-y-auto p-4 lg:p-6">
        <slot />
      </main>
    </div>
  </div>
</template>
