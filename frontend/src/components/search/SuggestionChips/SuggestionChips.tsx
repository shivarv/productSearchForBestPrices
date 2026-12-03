import styles from "./SuggestionChips.module.css";

const DEFAULTS = ["Chicken breast", "Ground beef", "Whole milk", "Eggs"];

interface Props {
  onPick: (term: string) => void;
  items?: string[];
}

export function SuggestionChips({ onPick, items = DEFAULTS }: Props) {
  return (
    <div className={styles.wrap}>
      <span className={styles.label}>Try:</span>
      {items.map((t) => (
        <button key={t} type="button" className={styles.chip} onClick={() => onPick(t)}>
          {t}
        </button>
      ))}
    </div>
  );
}
