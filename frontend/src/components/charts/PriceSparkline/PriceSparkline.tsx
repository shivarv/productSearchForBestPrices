import { useEffect, useState } from "react";
import { trackedItemsApi } from "../../../api/endpoints";
import { money } from "../../../utils/format";
import styles from "./PriceSparkline.module.css";

const W = 300;
const H = 48;

/** Best comparable price per check, as a tiny line chart. */
export function PriceSparkline({ itemId, refreshKey }: { itemId: number; refreshKey?: unknown }) {
  const [points, setPoints] = useState<number[]>([]);

  useEffect(() => {
    trackedItemsApi
      .history(itemId, 30)
      .then((rows) => {
        const best = new Map<string, number>();
        for (const r of rows) {
          const v = Number(r.unit_price ?? r.price);
          const prev = best.get(r.captured_at);
          if (prev === undefined || v < prev) best.set(r.captured_at, v);
        }
        setPoints([...best.values()]);
      })
      .catch(() => setPoints([]));
  }, [itemId, refreshKey]);

  if (points.length < 2) {
    return <p className={styles.empty}>History appears after a few checks.</p>;
  }

  const min = Math.min(...points);
  const max = Math.max(...points);
  const span = max - min || 1;
  const d = points
    .map((p, i) => {
      const x = (i / (points.length - 1)) * W;
      const y = H - 4 - ((p - min) / span) * (H - 8);
      return `${i ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");

  return (
    <svg className={styles.svg} viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none"
         role="img" aria-label={`Price range ${money(min)} to ${money(max)}`}>
      <path d={d} fill="none" stroke="currentColor" strokeWidth="2"
            vectorEffect="non-scaling-stroke" />
    </svg>
  );
}
