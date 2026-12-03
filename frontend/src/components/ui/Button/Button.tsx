import type { ButtonHTMLAttributes } from "react";
import { Icon } from "../Icon/Icon";
import type { IconName } from "../Icon/Icon";
import styles from "./Button.module.css";

type Variant = "primary" | "secondary" | "ghost" | "danger";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: "md" | "sm";
  fullWidth?: boolean;
  icon?: IconName;
}

export function Button({
  variant = "primary",
  size = "md",
  fullWidth,
  icon,
  className = "",
  children,
  ...rest
}: Props) {
  const classes = [
    styles.button,
    styles[variant],
    size === "sm" && styles.small,
    fullWidth && styles.full,
    className,
  ]
    .filter(Boolean)
    .join(" ");
  return (
    <button className={classes} {...rest}>
      {icon && <Icon name={icon} size={size === "sm" ? 14 : 16} />}
      {children}
    </button>
  );
}
