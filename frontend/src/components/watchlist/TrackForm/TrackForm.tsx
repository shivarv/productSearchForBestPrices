import { useState } from "react";
import type { FormEvent } from "react";
import type { TrackedItemCreate } from "../../../types";
import { Button } from "../../ui/Button/Button";
import { Input } from "../../ui/Input/Input";
import styles from "./TrackForm.module.css";

interface Props {
  onSubmit: (data: TrackedItemCreate) => Promise<unknown>;
}

export function TrackForm({ onSubmit }: Props) {
  const [query, setQuery] = useState("");
  const [target, setTarget] = useState("");
  const [drop, setDrop] = useState("15");
  const [zip, setZip] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      await onSubmit({
        query: query.trim(),
        target_price: target ? Number(target) : null,
        drop_percent: Number(drop) || 15,
        zip_code: zip || null,
      });
      setQuery("");
      setTarget("");
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <form className={styles.form} onSubmit={submit}>
      <Input
        className={styles.query}
        label="What to watch"
        placeholder="e.g. chicken breast"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        required
        minLength={2}
      />
      <Input
        label="Target price"
        placeholder="Any"
        prefix="$"
        suffix="/unit"
        type="number"
        step="0.01"
        min="0"
        value={target}
        onChange={(e) => setTarget(e.target.value)}
      />
      <Input
        label="Alert on drop"
        suffix="%"
        type="number"
        min="1"
        max="89"
        value={drop}
        onChange={(e) => setDrop(e.target.value)}
      />
      <Input
        className={styles.zip}
        label="Zip code"
        placeholder="Optional"
        inputMode="numeric"
        pattern="\d{5}"
        maxLength={5}
        value={zip}
        onChange={(e) => setZip(e.target.value.replace(/\D/g, ""))}
      />
      <Button type="submit" icon="plus" disabled={saving} className={styles.submit}>
        {saving ? "Adding…" : "Track"}
      </Button>
      {error && <p className={styles.error}>{error}</p>}
    </form>
  );
}
