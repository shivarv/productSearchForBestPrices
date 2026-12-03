import type { Offer } from "../types";

const usd = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });

export const money = (v: string | number | null | undefined) =>
  v == null ? "—" : usd.format(Number(v));

export function unitLabel(o: Pick<Offer, "unit" | "unit_price">): string | null {
  return o.unit && o.unit_price ? `${money(o.unit_price)}/${o.unit}` : null;
}

export function timeAgo(iso: string | null): string {
  if (!iso) return "never";
  const mins = Math.round((Date.now() - new Date(iso).getTime()) / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.round(mins / 60);
  return hrs < 24 ? `${hrs}h ago` : `${Math.round(hrs / 24)}d ago`;
}
