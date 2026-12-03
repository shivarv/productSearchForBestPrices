import { useEffect, useState } from "react";
import { metaApi } from "../../../api/endpoints";
import { Icon } from "../../ui/Icon/Icon";
import styles from "./DemoBanner.module.css";

const DISMISS_KEY = "pricewatch.demoBannerDismissed";

function wasDismissed(): boolean {
  try {
    return sessionStorage.getItem(DISMISS_KEY) === "1";
  } catch {
    return false;
  }
}

export function DemoBanner() {
  const [demo, setDemo] = useState(false);
  const [dismissed, setDismissed] = useState(wasDismissed);

  useEffect(() => {
    metaApi
      .get()
      .then((m) => setDemo(m.demo_mode))
      .catch(() => setDemo(false));
  }, []);

  const dismiss = () => {
    setDismissed(true);
    try {
      sessionStorage.setItem(DISMISS_KEY, "1");
    } catch {
      /* storage unavailable; dismiss for this page view only */
    }
  };

  if (!demo || dismissed) return null;
  return (
    <div className={styles.banner} role="status">
      <div className={styles.inner}>
        <Icon name="info" size={14} className={styles.icon} />
        <p className={styles.text}>
          <span className={styles.strong}>Demo mode.</span> Prices tagged “Demo” are simulated,
          including random sales. Connect a real store (e.g. Kroger) for live prices.
        </p>
        <button className={styles.close} onClick={dismiss} aria-label="Dismiss">
          <Icon name="x" size={14} />
        </button>
      </div>
    </div>
  );
}
