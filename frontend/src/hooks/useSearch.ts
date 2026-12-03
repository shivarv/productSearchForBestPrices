import { useCallback, useState } from "react";
import { searchApi } from "../api/endpoints";
import type { SearchResponse } from "../types";

export function useSearch() {
  const [data, setData] = useState<SearchResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const search = useCallback(async (q: string, zip?: string) => {
    setLoading(true);
    setError(null);
    try {
      setData(await searchApi.search(q, zip));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }, []);

  return { data, loading, error, search };
}
