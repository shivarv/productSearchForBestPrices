import type { ReactNode } from "react";
import { Icon } from "../Icon/Icon";
import type { IconName } from "../Icon/Icon";
import styles from "./EmptyState.module.css";

interface Props {
  title: string;
  icon?: IconName;
  children?: ReactNode;
}

export function EmptyState({ title, icon = "tag", children }: Props) {
  return (
    <div className={styles.empty}>
      <span className={styles.icon}>
        <Icon name={icon} size={20} />
      </span>
      <p className={styles.title}>{title}</p>
      {children && <div className={styles.body}>{children}</div>}
    </div>
  );
}
