import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { trackedItemsApi } from "../api/endpoints";
import { PageContainer } from "../components/layout/PageContainer/PageContainer";
import { OfferList } from "../components/search/OfferList/OfferList";
import { SearchBar } from "../components/search/SearchBar/SearchBar";
import { Button } from "../components/ui/Button/Button";
import { Card } from "../components/ui/Card/Card";
import { EmptyState } from "../components/ui/EmptyState/EmptyState";
import { Spinner } from "../components/ui/Spinner/Spinner";
import { useSearch } from "../hooks/useSearch";
import styles from "./Pages.module.css";

export function SearchPage() {
  const { data, loading, error, search } = useSearch();
  const [zip, setZip] = useState<string | undefined>();
  const [tracking, setTracking] = useState(false);
  const navigate = useNavigate();

  const onSearch = (q: string, z?: string) => {
    setZip(z);
    void search(q, z);
  };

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
    <PageContainer title="Find the best price" subtitle="Search groceries and everyday items across stores.">
      <Card className={styles.section}>
        <SearchBar onSearch={onSearch} loading={loading} />
      </Card>

      {error && <p className={styles.error}>{error}</p>}
      {data && Object.keys(data.errors).length > 0 && (
        <p className={styles.warning}>Some sources failed: {Object.keys(data.errors).join(", ")}</p>
      )}

      {loading && <Spinner />}

      {!loading && data && (
        <>
          <div className={styles.toolbar}>
            <p className={styles.resultsTitle}>
              {data.offers.length} offers for “{data.query}”, cheapest per unit first
            </p>
            <Button onClick={track} disabled={tracking}>
              {tracking ? "Adding…" : "🔔 Track & alert me"}
            </Button>
          </div>
          {data.offers.length ? (
            <OfferList offers={data.offers} />
          ) : (
            <EmptyState title="No offers found" />
          )}
        </>
      )}
    </PageContainer>
  );
}
