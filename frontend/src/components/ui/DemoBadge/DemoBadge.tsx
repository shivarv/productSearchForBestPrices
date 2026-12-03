import { Badge } from "../Badge/Badge";

/** Marks a price that came from the fake mock provider. */
export function DemoBadge({ source }: { source: string }) {
  return source === "mock" ? <Badge tone="demo">Demo price</Badge> : null;
}
