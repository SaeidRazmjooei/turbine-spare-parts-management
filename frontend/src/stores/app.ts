/**
 * Application-level store for global UI state (sidebar, theme, etc.).
 */
import { defineStore } from "pinia";
import { ref, watch } from "vue";

export type ThemeMode = "light" | "dark" | "system";

export const useAppStore = defineStore("app", () => {
  const sidebarCollapsed = ref(false);
  const sidebarMobileOpen = ref(false);
  const currentModule = ref("dashboard");
  const theme = ref<ThemeMode>(
    (localStorage.getItem("theme") as ThemeMode) || "light"
  );

  // --- Theme ---
  function setTheme(mode: ThemeMode): void {
    theme.value = mode;
    localStorage.setItem("theme", mode);
    applyTheme(mode);
  }

  function toggleTheme(): void {
    const next: ThemeMode = theme.value === "dark" ? "light" : "dark";
    setTheme(next);
  }

  function applyTheme(mode: ThemeMode): void {
    const isDark =
      mode === "dark" ||
      (mode === "system" &&
        window.matchMedia("(prefers-color-scheme: dark)").matches);
    document.documentElement.classList.toggle("dark", isDark);
  }

  // Initialize theme on load
  applyTheme(theme.value);
  watch(theme, applyTheme);

  // --- Sidebar ---
  function toggleSidebar(): void {
    sidebarCollapsed.value = !sidebarCollapsed.value;
  }

  function toggleMobileSidebar(): void {
    sidebarMobileOpen.value = !sidebarMobileOpen.value;
  }

  function closeMobileSidebar(): void {
    sidebarMobileOpen.value = false;
  }

  function setCurrentModule(module: string): void {
    currentModule.value = module;
  }

  return {
    sidebarCollapsed,
    sidebarMobileOpen,
    currentModule,
    theme,
    toggleSidebar,
    toggleMobileSidebar,
    closeMobileSidebar,
    setCurrentModule,
    setTheme,
    toggleTheme,
  };
});
