import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Button } from "../../ui/Button/Button";
import { Input } from "../../ui/Input/Input";
import styles from "./SearchBar.module.css";

interface Props {
  initialQuery?: string;
  initialZip?: string;
  onSearch: (query: string, zip?: string) => void;
  loading?: boolean;
}

export function SearchBar({ initialQuery = "", initialZip = "", onSearch, loading }: Props) {
  const [query, setQuery] = useState(initialQuery);
  const [zip, setZip] = useState(initialZip);

  useEffect(() => setQuery(initialQuery), [initialQuery]);

  const submit = (e: FormEvent) => {
    e.preventDefault();
    if (query.trim().length >= 2) onSearch(query.trim(), zip || undefined);
  };

  return (
    <form className={styles.form} onSubmit={submit} role="search">
      <Input
        className={styles.query}
        label="Product"
        placeholder="Chicken breast, milk, ground beef…"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        autoFocus
      />
      <Input
        label="Zip code"
        placeholder="Optional"
        inputMode="numeric"
        pattern="\d{5}"
        maxLength={5}
        value={zip}
        onChange={(e) => setZip(e.target.value.replace(/\D/g, ""))}
      />
      <Button type="submit" icon="search" disabled={loading} className={styles.submit}>
        {loading ? "Searching…" : "Search"}
      </Button>
    </form>
  );
}
