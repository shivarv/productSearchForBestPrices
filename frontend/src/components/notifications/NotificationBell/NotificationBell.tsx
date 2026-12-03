import { NavLink } from "react-router-dom";
import { useNotificationsBadge } from "../../../hooks/NotificationsContext";
import { Icon } from "../../ui/Icon/Icon";
import styles from "./NotificationBell.module.css";

export function NotificationBell() {
  const { unread } = useNotificationsBadge();
  return (
    <NavLink
      to="/notifications"
      className={({ isActive }) => `${styles.bell} ${isActive ? styles.active : ""}`}
      aria-label={`Alerts, ${unread} unread`}
    >
      <Icon name="bell" size={18} />
      {unread > 0 && <span className={styles.count}>{unread > 99 ? "99+" : unread}</span>}
    </NavLink>
  );
}
