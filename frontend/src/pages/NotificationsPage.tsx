import { PageContainer } from "../components/layout/PageContainer/PageContainer";
import { SectionHeader } from "../components/layout/SectionHeader/SectionHeader";
import { NotificationItem } from "../components/notifications/NotificationItem/NotificationItem";
import { Button } from "../components/ui/Button/Button";
import { EmptyState } from "../components/ui/EmptyState/EmptyState";
import { Spinner } from "../components/ui/Spinner/Spinner";
import { useNotificationsBadge } from "../hooks/NotificationsContext";
import { useNotifications } from "../hooks/useNotifications";
import styles from "./Pages.module.css";

export function NotificationsPage() {
  const { items, loading, markRead, markAllRead } = useNotifications();
  const { unread, desktopAlertsEnabled, enableDesktopAlerts } = useNotificationsBadge();

  const actions = (
    <>
      {!desktopAlertsEnabled && (
        <Button variant="secondary" size="sm" icon="bell" onClick={() => void enableDesktopAlerts()}>
          Enable desktop alerts
        </Button>
      )}
      {unread > 0 && (
        <Button variant="ghost" size="sm" onClick={() => void markAllRead()}>
          Mark all read
        </Button>
      )}
    </>
  );

  return (
    <PageContainer title="Alerts" subtitle="Price drops on the items you track." actions={actions}>
      {loading ? (
        <Spinner />
      ) : items.length === 0 ? (
        <EmptyState title="No alerts yet" icon="bell">
          Track an item and we’ll tell you here and by email when it gets cheap.
        </EmptyState>
      ) : (
        <section>
          <SectionHeader title="Recent" meta={`${unread} unread`} />
          <div className={styles.stack}>
            {items.map((n) => (
              <NotificationItem key={n.id} notification={n} onMarkRead={(id) => void markRead(id)} />
            ))}
          </div>
        </section>
      )}
    </PageContainer>
  );
}
