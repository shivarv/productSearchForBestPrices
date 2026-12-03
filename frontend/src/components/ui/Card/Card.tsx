import type { HTMLAttributes } from "react";
import styles from "./Card.module.css";

interface Props extends HTMLAttributes<HTMLDivElement> {
  muted?: boolean;
  interactive?: boolean;
}

export function Card({ muted, interactive, className = "", ...rest }: Props) {
  const classes = [styles.card, muted && styles.muted, interactive && styles.interactive, className]
    .filter(Boolean)
    .join(" ");
  return <div className={classes} {...rest} />;
}
