import styles from "./RetailerMark.module.css";

const COLORS = ["c0", "c1", "c2", "c3", "c4", "c5"] as const;

function colorFor(name: string) {
  let h = 0;
  for (const ch of name) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return COLORS[h % COLORS.length];
}

/** Product image if we have one, otherwise the store's initial on a stable color. */
export function RetailerMark({ retailer, imageUrl }: { retailer: string; imageUrl?: string | null }) {
  if (imageUrl) {
    return (
      <span className={styles.mark}>
        <img src={imageUrl} alt="" className={styles.img} loading="lazy" />
      </span>
    );
  }
  return (
    <span className={`${styles.mark} ${styles[colorFor(retailer)]}`} aria-hidden>
      {retailer.charAt(0).toUpperCase()}
    </span>
  );
}
