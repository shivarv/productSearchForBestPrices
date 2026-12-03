import type { ReactNode } from "react";
import styles from "./PageContainer.module.css";

interface Props {
  title: string;
  subtitle?: string;
  children: ReactNode;
}

export function PageContainer({ title, subtitle, children }: Props) {
  return (
    <main className={styles.container}>
      <h1 className={styles.heading}>{title}</h1>
      {subtitle && <p className={styles.subtitle}>{subtitle}</p>}
      {children}
    </main>
  );
}
