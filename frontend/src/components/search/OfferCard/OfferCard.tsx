import type { Offer } from "../../../types";
import { money, unitLabel } from "../../../utils/format";
import { Badge } from "../../ui/Badge/Badge";
import { Card } from "../../ui/Card/Card";
import { DemoBadge } from "../../ui/DemoBadge/DemoBadge";
import styles from "./OfferCard.module.css";

export function OfferCard({ offer, best }: { offer: Offer; best?: boolean }) {
  const perUnit = unitLabel(offer);
  return (
    <Card>
      <div className={styles.row}>
        {offer.image_url ? (
          <img src={offer.image_url} alt="" className={styles.thumb} loading="lazy" />
        ) : (
          <div className={styles.thumb} aria-hidden />
        )}
        <div className={styles.body}>
          <p className={styles.title} title={offer.title}>
            {offer.url ? (
              <a href={offer.url} target="_blank" rel="noreferrer">
                {offer.title}
              </a>
            ) : (
              offer.title
            )}
          </p>
          <p className={styles.meta}>
            {offer.retailer ?? "Unknown store"} · {offer.source}
          </p>
          <div className={styles.badges}>
            {best && <Badge tone="success">Best price</Badge>}
            <DemoBadge source={offer.source} />
          </div>
        </div>
        <div className={styles.priceCol}>
          <p className={styles.price}>{money(offer.price)}</p>
          {perUnit && <p className={styles.unit}>{perUnit}</p>}
        </div>
      </div>
    </Card>
  );
}
