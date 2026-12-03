import type { TrackedItem } from "../../../types";
import { money, timeAgo, unitLabel } from "../../../utils/format";
import { PriceSparkline } from "../../charts/PriceSparkline/PriceSparkline";
import { Badge } from "../../ui/Badge/Badge";
import { Button } from "../../ui/Button/Button";
import { Card } from "../../ui/Card/Card";
import { DemoBadge } from "../../ui/DemoBadge/DemoBadge";
import styles from "./WatchItemCard.module.css";

interface Props {
  item: TrackedItem;
  onCheck: (id: number) => void;
  onToggle: (item: TrackedItem) => void;
  onRemove: (id: number) => void;
}

export function WatchItemCard({ item, onCheck, onToggle, onRemove }: Props) {
  const best = item.best_offer;
  const comparable = best ? Number(best.unit_price ?? best.price) : null;
  const atTarget =
    comparable != null && item.target_price != null && comparable <= Number(item.target_price);

  return (
    <Card muted={!item.is_active}>
      <div className={styles.top}>
        <div>
          <h3 className={styles.name}>{item.query}</h3>
          <p className={styles.meta}>
            Target {money(item.target_price)} · alert on {Number(item.drop_percent)}% drop
            {item.zip_code && ` · ${item.zip_code}`}
          </p>
          <p className={styles.meta}>Checked {timeAgo(item.last_checked_at)}</p>
        </div>
        <div className={styles.price}>
          {best ? unitLabel(best) ?? money(best.price) : "—"}
          <div className={styles.badges}>
            {atTarget && <Badge tone="deal">At target!</Badge>}
            {best && <DemoBadge source={best.source} />}
          </div>
        </div>
      </div>

      {best && (
        <p className={styles.offer}>
          Best: {best.title} at {best.retailer ?? best.source} ({money(best.price)})
        </p>
      )}

      <div className={styles.chart}>
        <PriceSparkline itemId={item.id} refreshKey={item.last_checked_at} />
      </div>

      <div className={styles.actions}>
        <Button size="sm" variant="secondary" onClick={() => onCheck(item.id)}>
          Check now
        </Button>
        <Button size="sm" variant="ghost" onClick={() => onToggle(item)}>
          {item.is_active ? "Pause" : "Resume"}
        </Button>
        <Button size="sm" variant="danger" onClick={() => onRemove(item.id)}>
          Remove
        </Button>
      </div>
    </Card>
  );
}
