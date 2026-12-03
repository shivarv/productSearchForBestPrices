import { useCallback, useEffect, useState } from "react";
import { trackedItemsApi } from "../api/endpoints";
import type { TrackedItem, TrackedItemCreate } from "../types";

export function useTrackedItems() {
  const [items, setItems] = useState<TrackedItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      setItems(await trackedItemsApi.list());
      setError(null);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const replace = (updated: TrackedItem) =>
    setItems((prev) => prev.map((i) => (i.id === updated.id ? updated : i)));

  const create = async (data: TrackedItemCreate) => {
    const item = await trackedItemsApi.create(data);
    setItems((prev) => [item, ...prev]);
    return item;
  };

  const remove = async (id: number) => {
    await trackedItemsApi.remove(id);
    setItems((prev) => prev.filter((i) => i.id !== id));
  };

  const checkNow = async (id: number) => replace(await trackedItemsApi.checkNow(id));

  const toggleActive = async (item: TrackedItem) =>
    replace(await trackedItemsApi.update(item.id, { is_active: !item.is_active }));

  return { items, loading, error, refresh, create, remove, checkNow, toggleActive };
}
