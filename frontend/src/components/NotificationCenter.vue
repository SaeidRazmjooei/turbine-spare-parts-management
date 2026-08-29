<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from "vue";
import { useRouter } from "vue-router";
import { notificationsApi } from "@/services/notifications";
import type { Notification } from "@/types/notifications";

const router = useRouter();
const isOpen = ref(false);
const notifications = ref<Notification[]>([]);
const unreadCount = ref(0);
const loading = ref(false);
const dropdownRef = ref<HTMLElement | null>(null);

let pollInterval: ReturnType<typeof setInterval> | null = null;

const priorityStyles: Record<string, string> = {
  critical: "border-l-red-500 bg-red-50 dark:bg-red-950/30",
  high: "border-l-orange-500 bg-orange-50 dark:bg-orange-950/20",
  medium: "border-l-yellow-500",
  low: "border-l-blue-500",
};

const categoryIcons: Record<string, string> = {
  stock: "📦",
  procurement: "📋",
  maintenance: "🔧",
  risk: "⚠️",
  system: "⚙️",
  inventory: "📊",
};

const typeIcons: Record<string, string> = {
  info: "ℹ️",
  warning: "⚠️",
  error: "🚨",
  task: "📋",
};

const recentNotifications = computed(() => notifications.value.slice(0, 8));

function formatTime(dateStr: string): string {
  const d = new Date(dateStr);
  const now = new Date();
  const diffMs = now.getTime() - d.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  if (diffMins < 1) return "Just now";
  if (diffMins < 60) return `${diffMins}m ago`;
  const diffHrs = Math.floor(diffMins / 60);
  if (diffHrs < 24) return `${diffHrs}h ago`;
  const diffDays = Math.floor(diffHrs / 24);
  return `${diffDays}d ago`;
}

async function fetchNotifications(): Promise<void> {
  try {
    const [listRes, countRes] = await Promise.all([
      notificationsApi.list({ page_size: 8, is_read: false }),
      notificationsApi.unreadCount(),
    ]);
    notifications.value = listRes.data.results ?? listRes.data.data?.results ?? [];
    unreadCount.value = countRes.data.count ?? 0;
  } catch {
    // Non-critical failure
  }
}

async function markRead(id: string): Promise<void> {
  try {
    await notificationsApi.markRead(id);
    const n = notifications.value.find((x) => x.id === id);
    if (n) n.is_read = true;
    unreadCount.value = Math.max(0, unreadCount.value - 1);
  } catch {
    // Non-critical
  }
}

async function markAllRead(): Promise<void> {
  try {
    await notificationsApi.markAllRead();
    notifications.value.forEach((n) => (n.is_read = true));
    unreadCount.value = 0;
  } catch {
    // Non-critical
  }
}

function handleNotificationClick(notification: Notification): void {
  if (!notification.is_read) {
    markRead(notification.id);
  }
  isOpen.value = false;
  if (notification.link_url) {
    router.push(notification.link_url);
  }
}

function toggle(): void {
  isOpen.value = !isOpen.value;
}

function handleClickOutside(e: MouseEvent): void {
  if (dropdownRef.value && !dropdownRef.value.contains(e.target as Node)) {
    isOpen.value = false;
  }
}

onMounted(() => {
  fetchNotifications();
  pollInterval = setInterval(fetchNotifications, 30000);
  document.addEventListener("click", handleClickOutside);
});

onUnmounted(() => {
  if (pollInterval) clearInterval(pollInterval);
  document.removeEventListener("click", handleClickOutside);
});
</script>

<template>
  <div ref="dropdownRef" class="relative">
    <!-- Trigger button -->
    <button
      class="btn-icon btn-ghost relative"
      title="Notifications"
      @click="toggle"
    >
      <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"
        />
      </svg>
      <span
        v-if="unreadCount > 0"
        class="absolute -right-0.5 -top-0.5 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-red-500 px-1 text-[10px] font-bold text-white"
      >
        {{ unreadCount > 99 ? "99+" : unreadCount }}
      </span>
    </button>

    <!-- Dropdown panel -->
    <Transition
      enter-active-class="transition ease-out duration-200"
      enter-from-class="translate-y-1 opacity-0 scale-95"
      enter-to-class="translate-y-0 opacity-100 scale-100"
      leave-active-class="transition ease-in duration-150"
      leave-from-class="translate-y-0 opacity-100 scale-100"
      leave-to-class="translate-y-1 opacity-0 scale-95"
    >
      <div
        v-if="isOpen"
        class="absolute right-0 top-full z-50 mt-2 w-96 max-h-[500px] overflow-hidden rounded-xl border border-[var(--color-border)] bg-[var(--color-card)] shadow-2xl"
      >
        <!-- Header -->
        <div class="flex items-center justify-between border-b border-[var(--color-border)] px-4 py-3">
          <h3 class="text-sm font-semibold text-[var(--color-foreground)]">
            Notifications
          </h3>
          <button
            v-if="unreadCount > 0"
            class="text-xs text-primary-600 hover:text-primary-700 dark:text-primary-400"
            @click="markAllRead"
          >
            Mark all read
          </button>
        </div>

        <!-- Loading -->
        <div v-if="loading" class="flex items-center justify-center py-8">
          <div class="h-6 w-6 animate-spin rounded-full border-2 border-primary-600 border-t-transparent" />
        </div>

        <!-- Empty state -->
        <div v-else-if="recentNotifications.length === 0" class="py-8 text-center">
          <p class="text-sm text-[var(--color-muted)]">No notifications</p>
        </div>

        <!-- Notification list -->
        <div v-else class="max-h-[400px] overflow-y-auto">
          <div
            v-for="notification in recentNotifications"
            :key="notification.id"
            :class="[
              'flex cursor-pointer gap-3 border-l-4 px-4 py-3 transition-colors hover:bg-[var(--color-muted)]/5',
              priorityStyles[notification.priority] ?? 'border-l-gray-300',
              notification.is_read ? 'opacity-60' : '',
            ]"
            @click="handleNotificationClick(notification)"
          >
            <span class="mt-0.5 text-base">
              {{ categoryIcons[notification.category] ?? typeIcons[notification.notification_type] }}
            </span>
            <div class="min-w-0 flex-1">
              <div class="flex items-start justify-between gap-2">
                <p
                  :class="[
                    'text-sm font-medium text-[var(--color-foreground)]',
                    notification.is_read ? 'font-normal' : '',
                  ]"
                >
                  {{ notification.title }}
                </p>
                <span
                  v-if="!notification.is_read"
                  class="mt-1 h-2 w-2 flex-shrink-0 rounded-full bg-primary-500"
                />
              </div>
              <p class="mt-0.5 text-xs text-[var(--color-muted)] line-clamp-2">
                {{ notification.message }}
              </p>
              <p class="mt-1 text-[10px] text-[var(--color-muted)]">
                {{ formatTime(notification.created_at) }}
              </p>
            </div>
          </div>
        </div>

        <!-- Footer -->
        <div class="border-t border-[var(--color-border)] px-4 py-2 text-center">
          <button
            class="text-xs text-primary-600 hover:text-primary-700 dark:text-primary-400"
            @click="isOpen = false"
          >
            View all notifications
          </button>
        </div>
      </div>
    </Transition>
  </div>
</template>
