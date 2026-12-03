import type {
  AppMeta,
  AppNotification,
  SearchResponse,
  Snapshot,
  TrackedItem,
  TrackedItemCreate,
} from "../types";
import { request } from "./client";

const json = (body: unknown) => JSON.stringify(body);

export const searchApi = {
  search: (q: string, zip?: string) =>
    request<SearchResponse>(
      `/search?${new URLSearchParams({ q, ...(zip ? { zip } : {}) })}`,
    ),
};

export const trackedItemsApi = {
  list: () => request<TrackedItem[]>("/tracked-items"),
  create: (data: TrackedItemCreate) =>
    request<TrackedItem>("/tracked-items", { method: "POST", body: json(data) }),
  update: (id: number, data: Partial<TrackedItemCreate> & { is_active?: boolean }) =>
    request<TrackedItem>(`/tracked-items/${id}`, { method: "PATCH", body: json(data) }),
  remove: (id: number) => request<void>(`/tracked-items/${id}`, { method: "DELETE" }),
  checkNow: (id: number) =>
    request<TrackedItem>(`/tracked-items/${id}/check`, { method: "POST" }),
  history: (id: number, days = 90) =>
    request<Snapshot[]>(`/tracked-items/${id}/history?days=${days}`),
};

export const notificationsApi = {
  list: (unread = false) => request<AppNotification[]>(`/notifications?unread=${unread}`),
  unreadCount: () => request<{ unread: number }>("/notifications/unread-count"),
  markRead: (id: number) => request<void>(`/notifications/${id}/read`, { method: "POST" }),
  markAllRead: () => request<{ unread: number }>("/notifications/read-all", { method: "POST" }),
};

export const metaApi = {
  get: () => request<AppMeta>("/meta"),
};
