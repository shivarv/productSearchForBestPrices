import type { HTMLAttributes } from "react";
import styles from "./Card.module.css";

interface Props extends HTMLAttributes<HTMLDivElement> {
  muted?: boolean;
}

export function Card({ muted, className = "", ...rest }: Props) {
  return <div className={`${styles.card} ${muted ? styles.muted : ""} ${className}`} {...rest} />;
}
