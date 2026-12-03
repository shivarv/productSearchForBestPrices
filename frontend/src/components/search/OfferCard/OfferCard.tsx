import type { Offer } from "../../../types";
import { money } from "../../../utils/format";
import { Badge } from "../../ui/Badge/Badge";
import { Card } from "../../ui/Card/Card";
import { DemoBadge } from "../../ui/DemoBadge/DemoBadge";
import { RetailerMark } from "../../ui/RetailerMark/RetailerMark";
import styles from "./OfferCard.module.css";

export function OfferCard({ offer, best }: { offer: Offer; best?: boolean }) {
  const retailer = offer.retailer ?? "Store";
  const hasUnit = offer.unit && offer.unit_price;

  return (
    <Card interactive className={`${styles.card} ${best ? styles.best : ""}`}>
      <div className={styles.row}>
        <RetailerMark retailer={retailer} imageUrl={offer.image_url} />
        <div className={styles.body}>
          <p className={styles.title} title={offer.title}>
            {offer.url ? (
              <a href={offer.url} target="_blank" rel="noreferrer" className={styles.link}>
                {offer.title}
              </a>
            ) : (
              offer.title
            )}
          </p>
          <div className={styles.meta}>
            <span>{retailer}</span>
            {best && <Badge tone="success">Best value</Badge>}
            <DemoBadge source={offer.source} />
          </div>
        </div>
        <div className={styles.priceCol}>
          {hasUnit ? (
            <>
              <span className={styles.unitPrice}>
                {money(offer.unit_price)}
                <span className={styles.unit}>/{offer.unit}</span>
              </span>
              <span className={styles.total}>{money(offer.price)} total</span>
            </>
          ) : (
            <span className={styles.unitPrice}>{money(offer.price)}</span>
          )}
        </div>
      </div>
    </Card>
  );
}
