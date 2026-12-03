import { PageContainer } from "../components/layout/PageContainer/PageContainer";
import { SectionHeader } from "../components/layout/SectionHeader/SectionHeader";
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
  const active = items.filter((i) => i.is_active).length;

  return (
    <PageContainer
      title="Watchlist"
      subtitle="We re-check prices on a schedule and alert you in the app and by email when they drop."
    >
      <Card className={styles.section}>
        <h2 className={styles.cardTitle}>Track a new item</h2>
        <TrackForm onSubmit={(d) => afterChange(create(d))} />
      </Card>

      {error && <p className={styles.error}>{error}</p>}
      {loading ? (
        <Spinner />
      ) : (
        <section>
          {items.length > 0 && (
            <SectionHeader
              title={`Tracking ${items.length} item${items.length === 1 ? "" : "s"}`}
              meta={`${active} active`}
            />
          )}
          <WatchList
            items={items}
            onCheck={(id) => void afterChange(checkNow(id))}
            onToggle={(item) => void toggleActive(item)}
            onRemove={(id) => void remove(id)}
          />
        </section>
      )}
    </PageContainer>
  );
}
