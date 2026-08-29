<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from "vue";
import { useRouter } from "vue-router";
import { searchApi } from "@/services/search";
import type { SearchResultItem, SearchGroup, GlobalSearchResults } from "@/types/search";

const router = useRouter();
const isOpen = ref(false);
const query = ref("");
const loading = ref(false);
const selectedIndex = ref(-1);
const inputRef = ref<HTMLInputElement | null>(null);
const resultsContainerRef = ref<HTMLDivElement | null>(null);

let debounceTimer: ReturnType<typeof setTimeout> | null = null;

// Group config
const groupConfig: Record<string, { label: string; icon: string }> = {
  turbines: { label: "Turbines", icon: "🌀" },
  systems: { label: "Systems", icon: "🔗" },
  equipment: { label: "Equipment", icon: "⚙️" },
  components: { label: "Components", icon: "🔩" },
  spare_parts: { label: "Spare Parts", icon: "🔧" },
  suppliers: { label: "Suppliers", icon: "🤝" },
  warehouses: { label: "Warehouses", icon: "🏭" },
  procurement: { label: "Procurement", icon: "📋" },
};

const statusColors: Record<string, string> = {
  active: "bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300",
  inactive: "bg-gray-100 text-gray-600 dark:bg-gray-800 dark:text-gray-400",
  obsolete: "bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-300",
  draft: "bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-300",
  submitted: "bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-300",
  approved: "bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300",
  rejected: "bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-300",
  ordered: "bg-purple-100 text-purple-800 dark:bg-purple-900/30 dark:text-purple-300",
};

const searchResults = ref<GlobalSearchResults>({ turbines: [], systems: [], equipment: [], components: [], spare_parts: [], suppliers: [], warehouses: [], procurement: [] });

const allItems = computed<SearchResultItem[]>(() => {
  const items: SearchResultItem[] = [];
  const r = searchResults.value;
  for (const key of Object.keys(groupConfig) as (keyof GlobalSearchResults)[]) {
    items.push(...(r[key] ?? []));
  }
  return items;
});

const activeGroups = computed<SearchGroup[]>(() => {
  const groups: SearchGroup[] = [];
  const r = searchResults.value;
  for (const key of Object.keys(groupConfig) as (keyof GlobalSearchResults)[]) {
    const items = r[key] ?? [];
    if (items.length > 0) {
      groups.push({
        key,
        label: groupConfig[key].label,
        icon: groupConfig[key].icon,
        items,
      });
    }
  }
  return groups;
});

const totalResults = computed(() => allItems.value.length);

function emptyResults(): GlobalSearchResults {
  return { turbines: [], systems: [], equipment: [], components: [], spare_parts: [], suppliers: [], warehouses: [], procurement: [] };
}

function open(): void {
  isOpen.value = true;
  query.value = "";
  searchResults.value = emptyResults();
  selectedIndex.value = -1;
  nextTick(() => inputRef.value?.focus());
}

function close(): void {
  isOpen.value = false;
  query.value = "";
  searchResults.value = emptyResults();
  selectedIndex.value = -1;
}

function handleInput(): void {
  selectedIndex.value = -1;
  if (debounceTimer) clearTimeout(debounceTimer);

  if (query.value.trim().length < 2) {
    searchResults.value = emptyResults();
    loading.value = false;
    return;
  }

  loading.value = true;
  debounceTimer = setTimeout(async () => {
    try {
      const response = await searchApi.global(query.value.trim());
      searchResults.value = response.data.results ?? emptyResults();
    } catch {
      searchResults.value = emptyResults();
    } finally {
      loading.value = false;
    }
  }, 250);
}

function navigateTo(item: SearchResultItem): void {
  close();
  router.push(item.url);
}

function scrollSelectedIntoView(): void {
  nextTick(() => {
    const el = resultsContainerRef.value?.querySelector(`[data-index="${selectedIndex.value}"]`);
    el?.scrollIntoView({ block: "nearest" });
  });
}

function handleKeyDown(e: KeyboardEvent): void {
  if (!isOpen.value) return;

  switch (e.key) {
    case "ArrowDown":
      e.preventDefault();
      selectedIndex.value = Math.min(selectedIndex.value + 1, allItems.value.length - 1);
      scrollSelectedIntoView();
      break;
    case "ArrowUp":
      e.preventDefault();
      selectedIndex.value = Math.max(selectedIndex.value - 1, 0);
      scrollSelectedIntoView();
      break;
    case "Enter":
      e.preventDefault();
      if (selectedIndex.value >= 0 && allItems.value[selectedIndex.value]) {
        navigateTo(allItems.value[selectedIndex.value]);
      }
      break;
    case "Escape":
      e.preventDefault();
      close();
      break;
  }
}

// Global keyboard shortcut (Ctrl+K / Cmd+K)
function handleGlobalShortcut(e: KeyboardEvent): void {
  if ((e.metaKey || e.ctrlKey) && e.key === "k") {
    e.preventDefault();
    if (isOpen.value) {
      close();
    } else {
      open();
    }
  }
}

function handleOverlayClick(e: MouseEvent): void {
  if (e.target === e.currentTarget) {
    close();
  }
}

watch(isOpen, (val) => {
  if (val) {
    document.addEventListener("keydown", handleKeyDown);
  } else {
    document.removeEventListener("keydown", handleKeyDown);
  }
});

onMounted(() => {
  document.addEventListener("keydown", handleGlobalShortcut);
});

onUnmounted(() => {
  document.removeEventListener("keydown", handleGlobalShortcut);
  document.removeEventListener("keydown", handleKeyDown);
  if (debounceTimer) clearTimeout(debounceTimer);
});
</script>

<template>
  <!-- Search trigger button -->
  <button
    class="flex items-center gap-2 rounded-lg border border-[var(--color-border)] bg-[var(--color-background)] px-3 py-1.5 text-sm text-[var(--color-muted)] transition-colors hover:border-primary-400 hover:text-[var(--color-foreground)]"
    @click="open"
  >
    <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
    </svg>
    <span class="hidden sm:inline">Search</span>
    <kbd class="hidden rounded border border-[var(--color-border)] bg-[var(--color-muted)]/20 px-1.5 py-0.5 text-[10px] font-medium sm:inline">
      ⌘K
    </kbd>
  </button>

  <!-- Modal overlay -->
  <Teleport to="body">
    <Transition
      enter-active-class="transition ease-out duration-200"
      enter-from-class="opacity-0"
      enter-to-class="opacity-100"
      leave-active-class="transition ease-in duration-150"
      leave-from-class="opacity-100"
      leave-to-class="opacity-0"
    >
      <div
        v-if="isOpen"
        class="fixed inset-0 z-[100] flex items-start justify-center bg-black/50 pt-[10vh]"
        @click="handleOverlayClick"
      >
        <div
          class="w-full max-w-2xl overflow-hidden rounded-2xl border border-[var(--color-border)] bg-[var(--color-card)] shadow-2xl"
        >
          <!-- Search input -->
          <div class="flex items-center gap-3 border-b border-[var(--color-border)] px-4 py-3">
            <svg class="h-5 w-5 flex-shrink-0 text-[var(--color-muted)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
            <input
              ref="inputRef"
              v-model="query"
              type="text"
              placeholder="Search turbines, equipment, spare parts, suppliers..."
              class="flex-1 bg-transparent text-sm text-[var(--color-foreground)] placeholder-[var(--color-muted)] outline-none"
              @input="handleInput"
            />
            <div v-if="loading" class="h-4 w-4 animate-spin rounded-full border-2 border-primary-600 border-t-transparent" />
            <button
              class="rounded p-1 text-[var(--color-muted)] hover:bg-[var(--color-muted)]/10"
              @click="close"
            >
              <kbd class="text-xs">ESC</kbd>
            </button>
          </div>

          <!-- Results -->
          <div ref="resultsContainerRef" class="max-h-[60vh] overflow-y-auto">
            <!-- Empty state -->
            <div v-if="!loading && query.length >= 2 && totalResults === 0" class="py-12 text-center">
              <p class="text-sm text-[var(--color-muted)]">No results found for "{{ query }}"</p>
            </div>

            <!-- Hint -->
            <div v-else-if="query.length < 2 && !loading" class="py-8 text-center">
              <p class="text-sm text-[var(--color-muted)]">Type at least 2 characters to search</p>
              <p class="mt-2 text-xs text-[var(--color-muted)]">
                Search across turbines, equipment, spare parts, suppliers, procurement & more
              </p>
            </div>

            <!-- Grouped results -->
            <div v-else>
              <div
                v-for="group in activeGroups"
                :key="group.key"
                class="border-b border-[var(--color-border)] last:border-b-0"
              >
                <!-- Group header -->
                <div class="flex items-center gap-2 bg-[var(--color-muted)]/10 px-4 py-2">
                  <span class="text-sm">{{ group.icon }}</span>
                  <span class="text-xs font-semibold uppercase tracking-wider text-[var(--color-muted)]">
                    {{ group.label }}
                  </span>
                  <span class="text-xs text-[var(--color-muted)]">({{ group.items.length }})</span>
                </div>

                <!-- Group items -->
                <div
                  v-for="item in group.items"
                  :key="`${item.type}-${item.id}`"
                  :data-index="allItems.indexOf(item)"
                  :class="[
                    'flex cursor-pointer items-center gap-3 px-4 py-2.5 transition-colors',
                    allItems.indexOf(item) === selectedIndex
                      ? 'bg-primary-50 dark:bg-primary-950/30'
                      : 'hover:bg-[var(--color-muted)]/5',
                  ]"
                  @click="navigateTo(item)"
                  @mouseenter="selectedIndex = allItems.indexOf(item)"
                >
                  <div class="min-w-0 flex-1">
                    <div class="flex items-center gap-2">
                      <p class="truncate text-sm font-medium text-[var(--color-foreground)]">
                        {{ item.title }}
                      </p>
                      <span
                        :class="[
                          'flex-shrink-0 rounded-full px-1.5 py-0.5 text-[10px] font-medium capitalize',
                          statusColors[item.status] ?? 'bg-gray-100 text-gray-600',
                        ]"
                      >
                        {{ item.status }}
                      </span>
                    </div>
                    <p v-if="item.subtitle" class="mt-0.5 truncate text-xs text-[var(--color-muted)]">
                      {{ item.subtitle }}
                    </p>
                  </div>
                  <svg class="h-4 w-4 flex-shrink-0 text-[var(--color-muted)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
                  </svg>
                </div>
              </div>
            </div>
          </div>

          <!-- Footer -->
          <div class="flex items-center justify-between border-t border-[var(--color-border)] px-4 py-2 text-xs text-[var(--color-muted)]">
            <div class="flex items-center gap-3">
              <span>↑↓ Navigate</span>
              <span>↵ Open</span>
              <span>ESC Close</span>
            </div>
            <span v-if="totalResults > 0">{{ totalResults }} results</span>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>
