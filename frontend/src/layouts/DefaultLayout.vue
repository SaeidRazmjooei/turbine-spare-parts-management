<script setup lang="ts">
import { useAppStore } from "@/stores/app";
import { useAuthStore } from "@/stores/auth";
import { useRouter } from "vue-router";

const appStore = useAppStore();
const authStore = useAuthStore();
const router = useRouter();

const navigation = [
  { name: "Dashboard", route: "dashboard", icon: "📊" },
  { name: "Turbines", route: "turbines", icon: "🌀" },
  { name: "Equipment", route: "equipment", icon: "⚙️" },
  { name: "Spare Parts", route: "spare-parts", icon: "🔧" },
  { name: "Inventory", route: "inventory", icon: "📦" },
  { name: "Warehouses", route: "warehouses", icon: "🏭" },
  { name: "Repair Kits", route: "repair-kits", icon: "🛠️" },
  { name: "Procurement", route: "procurement", icon: "📋" },
  { name: "Suppliers", route: "suppliers", icon: "🤝" },
  { name: "Reports", route: "reports", icon: "📈" },
];

const adminNav = [
  { name: "Users", route: "admin-users", icon: "👥" },
  { name: "Roles", route: "admin-roles", icon: "🔐" },
];

async function handleLogout(): Promise<void> {
  await authStore.logout();
  router.push("/login");
}
</script>

<template>
  <div class="flex h-screen overflow-hidden bg-gray-50">
    <!-- Sidebar -->
    <aside
      class="flex flex-col border-r border-gray-200 bg-white transition-all duration-200"
      :class="appStore.sidebarCollapsed ? 'w-16' : 'w-64'"
    >
      <!-- Logo -->
      <div class="flex h-16 items-center border-b border-gray-200 px-4">
        <span class="text-xl">🌀</span>
        <span v-if="!appStore.sidebarCollapsed" class="ml-2 text-lg font-bold text-gray-900">
          Turbine
        </span>
      </div>

      <!-- Navigation -->
      <nav class="flex-1 overflow-y-auto px-3 py-4">
        <ul class="space-y-1">
          <li v-for="item in navigation" :key="item.route">
            <router-link
              :to="{ name: item.route }"
              class="flex items-center rounded-md px-3 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 hover:text-gray-900"
              active-class="bg-primary-50 text-primary-700"
            >
              <span class="text-lg">{{ item.icon }}</span>
              <span v-if="!appStore.sidebarCollapsed" class="ml-3">{{ item.name }}</span>
            </router-link>
          </li>
        </ul>

        <!-- Admin section -->
        <div v-if="authStore.isAdmin" class="mt-6">
          <p
            v-if="!appStore.sidebarCollapsed"
            class="mb-2 px-3 text-xs font-semibold uppercase tracking-wider text-gray-400"
          >
            Administration
          </p>
          <ul class="space-y-1">
            <li v-for="item in adminNav" :key="item.route">
              <router-link
                :to="{ name: item.route }"
                class="flex items-center rounded-md px-3 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 hover:text-gray-900"
                active-class="bg-primary-50 text-primary-700"
              >
                <span class="text-lg">{{ item.icon }}</span>
                <span v-if="!appStore.sidebarCollapsed" class="ml-3">{{ item.name }}</span>
              </router-link>
            </li>
          </ul>
        </div>
      </nav>

      <!-- User section -->
      <div class="border-t border-gray-200 p-4">
        <div class="flex items-center">
          <div class="flex h-8 w-8 items-center justify-center rounded-full bg-primary-100 text-sm font-bold text-primary-700">
            {{ authStore.fullName?.charAt(0) || "U" }}
          </div>
          <div v-if="!appStore.sidebarCollapsed" class="ml-3 flex-1">
            <p class="text-sm font-medium text-gray-900">{{ authStore.fullName }}</p>
            <p class="text-xs text-gray-500">{{ authStore.user?.department }}</p>
          </div>
          <button
            v-if="!appStore.sidebarCollapsed"
            class="ml-2 text-gray-400 hover:text-gray-600"
            title="Logout"
            @click="handleLogout"
          >
            🚪
          </button>
        </div>
      </div>
    </aside>

    <!-- Main content -->
    <div class="flex flex-1 flex-col overflow-hidden">
      <!-- Top bar -->
      <header class="flex h-16 items-center justify-between border-b border-gray-200 bg-white px-6">
        <button class="text-gray-500 hover:text-gray-700" @click="appStore.toggleSidebar">
          ☰
        </button>
        <div class="flex items-center space-x-4">
          <span class="text-gray-400">🔔</span>
        </div>
      </header>

      <!-- Page content -->
      <main class="flex-1 overflow-y-auto p-6">
        <slot />
      </main>
    </div>
  </div>
</template>
