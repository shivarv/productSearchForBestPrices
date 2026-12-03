import type { TrackedItem } from "../../../types";
import { EmptyState } from "../../ui/EmptyState/EmptyState";
import { WatchItemCard } from "../WatchItemCard/WatchItemCard";
import styles from "./WatchList.module.css";

interface Props {
  items: TrackedItem[];
  onCheck: (id: number) => void;
  onToggle: (item: TrackedItem) => void;
  onRemove: (id: number) => void;
}

export function WatchList({ items, ...handlers }: Props) {
  if (items.length === 0) {
    return (
      <EmptyState title="Nothing tracked yet" icon="list">
        Add something like “milk” or “chicken breast” above and we’ll alert you when it gets
        cheap.
      </EmptyState>
    );
  }
  return (
    <div className={styles.grid}>
      {items.map((item) => (
        <WatchItemCard key={item.id} item={item} {...handlers} />
      ))}
    </div>
  );
}
