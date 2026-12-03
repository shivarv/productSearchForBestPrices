import { useId } from "react";
import type { InputHTMLAttributes } from "react";
import styles from "./Input.module.css";

interface Props extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  prefix?: string;
  suffix?: string;
}

export function Input({ label, prefix, suffix, id, className = "", ...rest }: Props) {
  const autoId = useId();
  const inputId = id ?? autoId;
  return (
    <div className={`${styles.field} ${className}`}>
      {label && (
        <label htmlFor={inputId} className={styles.label}>
          {label}
        </label>
      )}
      <div className={styles.control}>
        {prefix && <span className={`${styles.adornment} ${styles.prefix}`}>{prefix}</span>}
        <input
          id={inputId}
          className={`${styles.input} ${prefix ? styles.withPrefix : ""}`}
          {...rest}
        />
        {suffix && <span className={`${styles.adornment} ${styles.suffix}`}>{suffix}</span>}
      </div>
    </div>
  );
}
