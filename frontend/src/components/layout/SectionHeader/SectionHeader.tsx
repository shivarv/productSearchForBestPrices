import type { ReactNode } from "react";
import styles from "./SectionHeader.module.css";

export function SectionHeader({ title, meta }: { title: string; meta?: ReactNode }) {
  return (
    <div className={styles.head}>
      <h2 className={styles.title}>{title}</h2>
      {meta && <div className={styles.meta}>{meta}</div>}
    </div>
  );
}
