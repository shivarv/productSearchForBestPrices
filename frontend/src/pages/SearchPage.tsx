import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { trackedItemsApi } from "../api/endpoints";
import { PageContainer } from "../components/layout/PageContainer/PageContainer";
import { OfferList } from "../components/search/OfferList/OfferList";
import { SearchBar } from "../components/search/SearchBar/SearchBar";
import { SuggestionChips } from "../components/search/SuggestionChips/SuggestionChips";
import { Button } from "../components/ui/Button/Button";
import { Card } from "../components/ui/Card/Card";
import { EmptyState } from "../components/ui/EmptyState/EmptyState";
import { Spinner } from "../components/ui/Spinner/Spinner";
import { useSearch } from "../hooks/useSearch";
import styles from "./Pages.module.css";

export function SearchPage() {
  const { data, loading, error, search } = useSearch();
  const [params, setParams] = useSearchParams();
  const [tracking, setTracking] = useState(false);
  const navigate = useNavigate();

  const q = params.get("q") ?? "";
  const zip = params.get("zip") ?? undefined;

  // The URL is the source of truth, so searches can be shared and reloaded.
  useEffect(() => {
    if (q.length >= 2) void search(q, zip);
  }, [q, zip, search]);

  const onSearch = (query: string, z?: string) =>
    setParams(z ? { q: query, zip: z } : { q: query });

  const track = async () => {
    if (!data) return;
    setTracking(true);
    try {
      await trackedItemsApi.create({ query: data.query, zip_code: zip ?? null });
      navigate("/watchlist");
    } finally {
      setTracking(false);
    }
  };

  return (
    <PageContainer
      title="Find the best price"
      subtitle="Compare groceries and everyday items across stores, ranked by price per unit."
    >
      <Card className={styles.section}>
        <SearchBar initialQuery={q} initialZip={zip} onSearch={onSearch} loading={loading} />
        {!q && <SuggestionChips onPick={(t) => onSearch(t, zip)} />}
      </Card>

      {error && <p className={styles.error}>{error}</p>}
      {data && Object.keys(data.errors).length > 0 && (
        <p className={styles.warning}>
          Some sources failed: {Object.keys(data.errors).join(", ")}
        </p>
      )}

      {loading && <Spinner />}

      {!loading && data && (
        <section>
          <div className={styles.resultsHead}>
            <p className={styles.resultsTitle}>
              {data.offers.length} offers for{" "}
              <span className={styles.resultsQuery}>“{data.query}”</span> · best value first
            </p>
            <Button icon="bell" onClick={track} disabled={tracking}>
              {tracking ? "Adding…" : "Track & alert me"}
            </Button>
          </div>
          {data.offers.length ? (
            <OfferList offers={data.offers} />
          ) : (
            <EmptyState title="No offers found" icon="search">
              Try a broader term like “milk” instead of a brand name.
            </EmptyState>
          )}
        </section>
      )}

      {!loading && !data && !error && (
        <EmptyState title="Search for something you buy often" icon="search">
          We’ll show prices from several stores and let you track it for price drops.
        </EmptyState>
      )}
    </PageContainer>
  );
}
