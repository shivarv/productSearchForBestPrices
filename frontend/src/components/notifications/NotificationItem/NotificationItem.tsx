import type { AppNotification } from "../../../types";
import { timeAgo } from "../../../utils/format";
import { Badge } from "../../ui/Badge/Badge";
import { Button } from "../../ui/Button/Button";
import { Card } from "../../ui/Card/Card";
import styles from "./NotificationItem.module.css";

const REASON_LABEL: Record<AppNotification["reason"], string> = {
  TARGET_HIT: "Target hit",
  BELOW_BASELINE: "Price drop",
  ALL_TIME_LOW: "All-time low",
};

interface Props {
  notification: AppNotification;
  onMarkRead: (id: number) => void;
}

export function NotificationItem({ notification: n, onMarkRead }: Props) {
  return (
    <Card className={n.is_read ? "" : styles.unread}>
      <div className={styles.row}>
        <div className="min-w-0">
          <p className={styles.title}>{n.title}</p>
          <p className={styles.message}>{n.message}</p>
          <div className={styles.meta}>
            <Badge tone="deal">{REASON_LABEL[n.reason]}</Badge>
            <span>{timeAgo(n.created_at)}</span>
            <span>via {n.channels.join(" + ")}</span>
          </div>
        </div>
        {!n.is_read && (
          <Button size="sm" variant="ghost" onClick={() => onMarkRead(n.id)}>
            Mark read
          </Button>
        )}
      </div>
    </Card>
  );
}
