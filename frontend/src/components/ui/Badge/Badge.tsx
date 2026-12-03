import type { ReactNode } from "react";
import styles from "./Badge.module.css";

interface Props {
  tone?: "neutral" | "success" | "deal" | "demo";
  children: ReactNode;
}

export function Badge({ tone = "neutral", children }: Props) {
  return <span className={`${styles.badge} ${styles[tone]}`}>{children}</span>;
}
