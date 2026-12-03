import type { Offer } from "../../../types";
import { OfferCard } from "../OfferCard/OfferCard";
import styles from "./OfferList.module.css";

export function OfferList({ offers }: { offers: Offer[] }) {
  return (
    <div className={styles.list}>
      {offers.map((o, i) => (
        <OfferCard key={`${o.source}-${o.retailer}-${o.title}-${i}`} offer={o} best={i === 0} />
      ))}
    </div>
  );
}
