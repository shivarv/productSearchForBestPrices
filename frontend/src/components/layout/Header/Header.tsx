import { NavLink } from "react-router-dom";
import { NotificationBell } from "../../notifications/NotificationBell/NotificationBell";
import { Icon } from "../../ui/Icon/Icon";
import type { IconName } from "../../ui/Icon/Icon";
import styles from "./Header.module.css";

const links: { to: string; label: string; icon: IconName }[] = [
  { to: "/", label: "Search", icon: "search" },
  { to: "/watchlist", label: "Watchlist", icon: "list" },
];

export function Header() {
  const cls = ({ isActive }: { isActive: boolean }) =>
    `${styles.link} ${isActive ? styles.active : ""}`;

  return (
    <header className={styles.header}>
      <div className={styles.inner}>
        <NavLink to="/" className={styles.brand} aria-label="PriceWatch home">
          <span className={styles.logo}>
            <Icon name="tag" size={18} />
          </span>
          <span className={styles.name}>
            Price<span className={styles.nameAccent}>Watch</span>
          </span>
        </NavLink>
        <div className={styles.right}>
          <nav className={styles.nav}>
            {links.map((l) => (
              <NavLink key={l.to} to={l.to} end className={cls} aria-label={l.label}>
                <Icon name={l.icon} size={15} />
                <span className={styles.linkLabel}>{l.label}</span>
              </NavLink>
            ))}
          </nav>
          <NotificationBell />
        </div>
      </div>
    </header>
  );
}
