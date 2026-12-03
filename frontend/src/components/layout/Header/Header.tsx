import { NavLink } from "react-router-dom";
import { NotificationBell } from "../../notifications/NotificationBell/NotificationBell";
import styles from "./Header.module.css";

const links = [
  { to: "/", label: "Search" },
  { to: "/watchlist", label: "Watchlist" },
];

export function Header() {
  const cls = ({ isActive }: { isActive: boolean }) =>
    `${styles.link} ${isActive ? styles.active : ""}`;

  return (
    <header className={styles.header}>
      <div className={styles.inner}>
        <NavLink to="/" className={styles.brand}>
          <span aria-hidden>🏷️</span>
          <span className={styles.hideOnMobile}>PriceWatch</span>
        </NavLink>
        <nav className={styles.nav}>
          {links.map((l) => (
            <NavLink key={l.to} to={l.to} end className={cls}>
              {l.label}
            </NavLink>
          ))}
          <NotificationBell />
        </nav>
      </div>
    </header>
  );
}
