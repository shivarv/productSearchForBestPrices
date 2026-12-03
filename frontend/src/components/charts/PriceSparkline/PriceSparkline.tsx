import { useEffect, useId, useState } from "react";
import { trackedItemsApi } from "../../../api/endpoints";
import { money } from "../../../utils/format";
import styles from "./PriceSparkline.module.css";

const W = 300;
const H = 56;
const PAD = 6;

/** Lowest comparable price per check over the last 30 days. */
export function PriceSparkline({ itemId, refreshKey }: { itemId: number; refreshKey?: unknown }) {
  const [points, setPoints] = useState<number[]>([]);
  const gradientId = useId();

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

  const min = points.length ? Math.min(...points) : 0;
  const max = points.length ? Math.max(...points) : 0;

  if (points.length < 2 || max === min) {
    return (
      <div className={styles.empty}>
        {points.length < 2
          ? "Price history builds up after a few checks"
          : `Steady at ${money(min)} across ${points.length} checks`}
      </div>
    );
  }

  const coords = points.map((p, i) => [
    (i / (points.length - 1)) * W,
    PAD + (1 - (p - min) / (max - min)) * (H - PAD * 2),
  ]);
  const line = coords.map(([x, y], i) => `${i ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
  const area = `${line} L${W},${H} L0,${H} Z`;
  const [lastX, lastY] = coords[coords.length - 1];

  return (
    <div className={styles.wrap}>
      <svg className={styles.svg} viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none"
           role="img" aria-label={`30-day price range ${money(min)} to ${money(max)}`}>
        <defs>
          <linearGradient id={gradientId} x1="0" x2="0" y1="0" y2="1">
            <stop offset="0%" stopColor="currentColor" stopOpacity="0.18" />
            <stop offset="100%" stopColor="currentColor" stopOpacity="0" />
          </linearGradient>
        </defs>
        <path d={area} fill={`url(#${gradientId})`} />
        <path d={line} fill="none" stroke="currentColor" strokeWidth="2"
              vectorEffect="non-scaling-stroke" strokeLinejoin="round" />
        <circle cx={lastX} cy={lastY} r="3" fill="currentColor" />
      </svg>
      <div className={styles.legend}>
        <span>30-day low <span className={styles.legendValue}>{money(min)}</span></span>
        <span>high <span className={styles.legendValue}>{money(max)}</span></span>
      </div>
    </div>
  );
}
