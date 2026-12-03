import { useState } from "react";
import type { FormEvent } from "react";
import { Button } from "../../ui/Button/Button";
import { Input } from "../../ui/Input/Input";
import styles from "./SearchBar.module.css";

interface Props {
  onSearch: (query: string, zip?: string) => void;
  loading?: boolean;
}

export function SearchBar({ onSearch, loading }: Props) {
  const [query, setQuery] = useState("");
  const [zip, setZip] = useState("");

  const submit = (e: FormEvent) => {
    e.preventDefault();
    if (query.trim().length >= 2) onSearch(query.trim(), zip || undefined);
  };

  return (
    <form className={styles.form} onSubmit={submit}>
      <Input
        label="Product"
        placeholder="e.g. chicken breast, milk, ground beef"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        autoFocus
      />
      <Input
        label="Zip (optional)"
        inputMode="numeric"
        pattern="\d{5}"
        maxLength={5}
        value={zip}
        onChange={(e) => setZip(e.target.value)}
      />
      <Button type="submit" disabled={loading}>
        {loading ? "Searching…" : "Search"}
      </Button>
    </form>
  );
}
