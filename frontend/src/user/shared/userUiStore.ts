import { create } from 'zustand';
import type { NotificationLevel, ToastItem } from '@/user/types/user.types';

interface UserUiState {
  sidebarCollapsed: boolean;
  mobileNavOpen: boolean;
  searchModalOpen: boolean;
  notificationsOpen: boolean;
  helpOpen: boolean;
  recentSearches: string[];
  toasts: ToastItem[];
  toggleSidebarCollapsed: () => void;
  setMobileNavOpen: (open: boolean) => void;
  setSearchModalOpen: (open: boolean) => void;
  setNotificationsOpen: (open: boolean) => void;
  setHelpOpen: (open: boolean) => void;
  recordSearchTerm: (term: string) => void;
  clearRecentSearches: () => void;
  pushToast: (level: NotificationLevel, title: string, message?: string) => void;
  dismissToast: (id: string) => void;
}

export const useUserUiStore = create<UserUiState>((set) => ({
  sidebarCollapsed: false,
  mobileNavOpen: false,
  searchModalOpen: false,
  notificationsOpen: false,
  helpOpen: false,
  recentSearches: [],
  toasts: [],
  toggleSidebarCollapsed: () =>
    set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),
  setMobileNavOpen: (mobileNavOpen) => set({ mobileNavOpen }),
  setSearchModalOpen: (searchModalOpen) => set({ searchModalOpen }),
  setNotificationsOpen: (notificationsOpen) => set({ notificationsOpen }),
  setHelpOpen: (helpOpen) => set({ helpOpen }),
  recordSearchTerm: (term) =>
    set((state) => {
      const cleaned = term.trim();
      if (!cleaned) {
        return state;
      }
      const next = [cleaned, ...state.recentSearches.filter((item) => item !== cleaned)].slice(
        0,
        6,
      );
      return { recentSearches: next };
    }),
  clearRecentSearches: () => set({ recentSearches: [] }),
  pushToast: (level, title, message) => {
    const id = `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`;
    set((state) => ({
      toasts: [...state.toasts.slice(-3), { id, level, title, message }],
    }));
  },
  dismissToast: (id) =>
    set((state) => ({
      toasts: state.toasts.filter((item) => item.id !== id),
    })),
}));
