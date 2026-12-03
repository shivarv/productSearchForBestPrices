import type { AppNotification } from "../../../types";
import { timeAgo } from "../../../utils/format";
import { Badge } from "../../ui/Badge/Badge";
import { Button } from "../../ui/Button/Button";
import { Card } from "../../ui/Card/Card";
import { Icon } from "../../ui/Icon/Icon";
import type { IconName } from "../../ui/Icon/Icon";
import styles from "./NotificationItem.module.css";

const REASON: Record<
  AppNotification["reason"],
  { label: string; icon: IconName; className: string }
> = {
  TARGET_HIT: { label: "Target hit", icon: "target", className: styles.targetHit },
  BELOW_BASELINE: { label: "Price drop", icon: "trendDown", className: styles.belowBaseline },
  ALL_TIME_LOW: { label: "All-time low", icon: "star", className: styles.allTimeLow },
};

/** Split the plain-text message into body lines and an optional offer URL. */
function parseMessage(message: string) {
  const lines = message.split("\n");
  const url = lines.find((l) => /^https?:\/\//.test(l.trim()));
  return { text: lines.filter((l) => l !== url).join("\n"), url };
}

interface Props {
  notification: AppNotification;
  onMarkRead: (id: number) => void;
}

export function NotificationItem({ notification: n, onMarkRead }: Props) {
  const reason = REASON[n.reason];
  const { text, url } = parseMessage(n.message);
  return (
    <Card className={n.is_read ? styles.read : ""}>
      <div className={styles.row}>
        <span className={`${styles.icon} ${reason.className}`}>
          <Icon name={reason.icon} size={18} />
        </span>
        <div className={styles.body}>
          <div className={styles.titleRow}>
            <p className={styles.title}>{n.title}</p>
            {!n.is_read && <span className={styles.unreadDot} aria-label="Unread" />}
          </div>
          <p className={styles.message}>{text}</p>
          {url && (
            <a href={url} target="_blank" rel="noreferrer" className={styles.link}>
              View offer <Icon name="external" size={12} />
            </a>
          )}
          <div className={styles.meta}>
            <Badge tone="deal">{reason.label}</Badge>
            <span>{timeAgo(n.created_at)}</span>
            <span>· via {n.channels.join(" + ")}</span>
            <span className={styles.spacer} />
            {!n.is_read && (
              <Button size="sm" variant="ghost" onClick={() => onMarkRead(n.id)}>
                Mark read
              </Button>
            )}
          </div>
        </div>
      </div>
    </Card>
  );
}
