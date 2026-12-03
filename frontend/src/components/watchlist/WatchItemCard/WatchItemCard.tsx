import type { TrackedItem } from "../../../types";
import { money, timeAgo } from "../../../utils/format";
import { PriceSparkline } from "../../charts/PriceSparkline/PriceSparkline";
import { Badge } from "../../ui/Badge/Badge";
import { Button } from "../../ui/Button/Button";
import { Card } from "../../ui/Card/Card";
import { DemoBadge } from "../../ui/DemoBadge/DemoBadge";
import { Icon } from "../../ui/Icon/Icon";
import type { IconName } from "../../ui/Icon/Icon";
import styles from "./WatchItemCard.module.css";

interface Props {
  item: TrackedItem;
  onCheck: (id: number) => void;
  onToggle: (item: TrackedItem) => void;
  onRemove: (id: number) => void;
}

function Chip({ icon, label, value }: { icon: IconName; label: string; value: string }) {
  return (
    <span className={styles.chip}>
      <Icon name={icon} size={12} />
      {label} <span className={styles.chipValue}>{value}</span>
    </span>
  );
}

export function WatchItemCard({ item, onCheck, onToggle, onRemove }: Props) {
  const best = item.best_offer;
  const hasUnit = best?.unit && best.unit_price;
  const comparable = best ? Number(best.unit_price ?? best.price) : null;
  const atTarget =
    comparable != null && item.target_price != null && comparable <= Number(item.target_price);

  return (
    <Card muted={!item.is_active} className={styles.card}>
      <div className={styles.top}>
        <div className={styles.titleBlock}>
          <h3 className={styles.name}>{item.query}</h3>
          <p className={styles.status}>
            <span className={`${styles.dot} ${item.is_active ? "" : styles.dotPaused}`} />
            {item.is_active ? "Watching" : "Paused"} · checked {timeAgo(item.last_checked_at)}
          </p>
        </div>
        <div className={styles.priceBlock}>
          {best ? (
            <span className={styles.price}>
              {money(hasUnit ? best.unit_price : best.price)}
              {hasUnit && <span className={styles.unit}>/{best.unit}</span>}
            </span>
          ) : (
            <span className={styles.noPrice}>No price yet</span>
          )}
          <div className={styles.badges}>
            {atTarget && <Badge tone="deal">At target</Badge>}
            {best && <DemoBadge source={best.source} />}
          </div>
        </div>
      </div>

      {best && (
        <div className={styles.bestDeal}>
          <div className={styles.bestBody}>
            <p className={styles.bestLabel}>Best at {best.retailer ?? best.source}</p>
            <p className={styles.bestTitle} title={best.title}>
              {best.title}
            </p>
          </div>
          <span className={styles.bestTotal}>{money(best.price)}</span>
        </div>
      )}

      <PriceSparkline itemId={item.id} refreshKey={item.last_checked_at} />

      <div className={styles.chips}>
        <Chip
          icon="target"
          label="Target"
          value={item.target_price ? `${money(item.target_price)}/unit` : "Any"}
        />
        <Chip icon="trendDown" label="Alert at" value={`−${Number(item.drop_percent)}%`} />
        {item.zip_code && <Chip icon="pin" label="Zip" value={item.zip_code} />}
      </div>

      <div className={styles.footer}>
        <Button size="sm" variant="ghost" icon="refresh" onClick={() => onCheck(item.id)}>
          Check now
        </Button>
        <Button
          size="sm"
          variant="ghost"
          icon={item.is_active ? "pause" : "play"}
          onClick={() => onToggle(item)}
        >
          {item.is_active ? "Pause" : "Resume"}
        </Button>
        <span className={styles.spacer} />
        <Button
          size="sm"
          variant="danger"
          icon="trash"
          onClick={() => onRemove(item.id)}
          aria-label={`Remove ${item.query}`}
        >
          Remove
        </Button>
      </div>
    </Card>
  );
}
