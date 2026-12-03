import { useEffect, useState } from "react";
import { metaApi } from "../../../api/endpoints";
import styles from "./DemoBanner.module.css";

export function DemoBanner() {
  const [demo, setDemo] = useState(false);

  useEffect(() => {
    metaApi
      .get()
      .then((m) => setDemo(m.demo_mode))
      .catch(() => setDemo(false));
  }, []);

  if (!demo) return null;
  return (
    <div className={styles.banner} role="status">
      <p className={styles.inner}>
        <span className={styles.strong}>Demo data:</span> prices marked “Demo price” are
        simulated, including random drops and sales. Connect a real source (e.g. Kroger) to see
        actual store prices.
      </p>
    </div>
  );
}
