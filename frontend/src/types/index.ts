export interface Offer {
  source: string;
  retailer: string | null;
  title: string;
  url: string | null;
  image_url: string | null;
  price: string;
  unit: string | null;
  unit_price: string | null;
}

export interface SearchResponse {
  query: string;
  offers: Offer[];
  errors: Record<string, string>;
}

export interface Snapshot extends Offer {
  id: number;
  captured_at: string;
}

export interface TrackedItem {
  id: number;
  query: string;
  category: string | null;
  preferred_unit: string | null;
  target_price: string | null;
  drop_percent: string;
  zip_code: string | null;
  sources: string[];
  is_active: boolean;
  last_checked_at: string | null;
  created_at: string;
  best_offer: Snapshot | null;
}

export interface TrackedItemCreate {
  query: string;
  target_price?: number | null;
  drop_percent?: number;
  zip_code?: string | null;
}

export interface AppNotification {
  id: number;
  tracked_item_id: number | null;
  reason: "TARGET_HIT" | "BELOW_BASELINE" | "ALL_TIME_LOW";
  title: string;
  message: string;
  channels: string[];
  is_read: boolean;
  created_at: string;
}

export interface AppMeta {
  providers: string[];
  demo_mode: boolean;
}
