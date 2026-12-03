import { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";
import type { ReactNode } from "react";
import { notificationsApi } from "../api/endpoints";

const POLL_MS = 30_000;

interface NotificationsState {
  unread: number;
  refresh: () => Promise<void>;
  setUnread: (n: number) => void;
  enableDesktopAlerts: () => Promise<void>;
  desktopAlertsEnabled: boolean;
}

const Ctx = createContext<NotificationsState | null>(null);

const canNotify = () => typeof window !== "undefined" && "Notification" in window;

export function NotificationsProvider({ children }: { children: ReactNode }) {
  const [unread, setUnread] = useState(0);
  const [desktopAlertsEnabled, setDesktopAlertsEnabled] = useState(
    canNotify() && Notification.permission === "granted",
  );
  const previous = useRef<number | null>(null);

  const refresh = useCallback(async () => {
    try {
      const { unread: count } = await notificationsApi.unreadCount();
      // New alerts since last poll -> show a desktop notification if allowed.
      if (previous.current !== null && count > previous.current && canNotify()
          && Notification.permission === "granted") {
        const [latest] = await notificationsApi.list(true);
        if (latest) new Notification(latest.title, { body: latest.message });
      }
      previous.current = count;
      setUnread(count);
    } catch {
      /* backend offline; try again next poll */
    }
  }, []);

  useEffect(() => {
    void refresh();
    const id = window.setInterval(refresh, POLL_MS);
    return () => window.clearInterval(id);
  }, [refresh]);

  const enableDesktopAlerts = async () => {
    if (!canNotify()) return;
    setDesktopAlertsEnabled((await Notification.requestPermission()) === "granted");
  };

  return (
    <Ctx.Provider
      value={{ unread, refresh, setUnread, enableDesktopAlerts, desktopAlertsEnabled }}
    >
      {children}
    </Ctx.Provider>
  );
}

export function useNotificationsBadge() {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error("useNotificationsBadge must be used inside NotificationsProvider");
  return ctx;
}
