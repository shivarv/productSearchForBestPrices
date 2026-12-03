import { useCallback, useEffect, useState } from "react";
import { notificationsApi } from "../api/endpoints";
import type { AppNotification } from "../types";
import { useNotificationsBadge } from "./NotificationsContext";

export function useNotifications() {
  const [items, setItems] = useState<AppNotification[]>([]);
  const [loading, setLoading] = useState(true);
  const { refresh: refreshBadge } = useNotificationsBadge();

  const load = useCallback(async () => {
    setItems(await notificationsApi.list());
    setLoading(false);
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const markRead = async (id: number) => {
    await notificationsApi.markRead(id);
    setItems((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
    await refreshBadge();
  };

  const markAllRead = async () => {
    await notificationsApi.markAllRead();
    setItems((prev) => prev.map((n) => ({ ...n, is_read: true })));
    await refreshBadge();
  };

  return { items, loading, markRead, markAllRead, reload: load };
}
