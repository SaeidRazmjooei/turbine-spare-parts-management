/**
 * Application-level store for global UI state (sidebar, theme, etc.).
 */
import { defineStore } from "pinia";
import { ref } from "vue";

export const useAppStore = defineStore("app", () => {
  const sidebarCollapsed = ref(false);
  const sidebarMobileOpen = ref(false);
  const currentModule = ref("dashboard");

  function toggleSidebar(): void {
    sidebarCollapsed.value = !sidebarCollapsed.value;
  }

  function toggleMobileSidebar(): void {
    sidebarMobileOpen.value = !sidebarMobileOpen.value;
  }

  function setCurrentModule(module: string): void {
    currentModule.value = module;
  }

  return {
    sidebarCollapsed,
    sidebarMobileOpen,
    currentModule,
    toggleSidebar,
    toggleMobileSidebar,
    setCurrentModule,
  };
});
