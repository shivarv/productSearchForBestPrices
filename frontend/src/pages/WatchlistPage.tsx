import { PageContainer } from "../components/layout/PageContainer/PageContainer";
import { Card } from "../components/ui/Card/Card";
import { Spinner } from "../components/ui/Spinner/Spinner";
import { TrackForm } from "../components/watchlist/TrackForm/TrackForm";
import { WatchList } from "../components/watchlist/WatchList/WatchList";
import { useNotificationsBadge } from "../hooks/NotificationsContext";
import { useTrackedItems } from "../hooks/useTrackedItems";
import styles from "./Pages.module.css";

export function WatchlistPage() {
  const { items, loading, error, create, remove, checkNow, toggleActive } = useTrackedItems();
  const { refresh: refreshBadge } = useNotificationsBadge();

  const afterChange = <T,>(p: Promise<T>) => p.then((r) => (void refreshBadge(), r));

  return (
    <PageContainer
      title="Watchlist"
      subtitle="We check prices on a schedule and alert you in the app and by email when they drop."
    >
      <Card className={styles.section}>
        <TrackForm onSubmit={(d) => afterChange(create(d))} />
      </Card>

      {error && <p className={styles.error}>{error}</p>}
      {loading ? (
        <Spinner />
      ) : (
        <WatchList
          items={items}
          onCheck={(id) => void afterChange(checkNow(id))}
          onToggle={(item) => void toggleActive(item)}
          onRemove={(id) => void remove(id)}
        />
      )}
    </PageContainer>
  );
}
