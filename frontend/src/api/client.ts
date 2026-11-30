export type Summary = {
  total: number;
  exceptions: number;
  on_track: number;
};

export type Delivery = {
  id: string;
  order_ref: string;
  city: string;
  status: string;
  hub_id: string;
  promised_by: string;
  created_at: string;
  customer_name: string;
  tracking_note: string;
  last_hub_scan_at: string | null;
  customer_contacted_at: string | null;
  last_ops_reply_at: string | null;
};

export type ExceptionItem = {
  delivery: Delivery;
  reasons: string[];
  priority_score: number;
  explanation: string[];
};

const CACHE_KEY = "swiftroute_cache_v1";

export type Snapshot = {
  summary: Summary;
  exceptions: ExceptionItem[];
  savedAt: string;
};

export function loadSnapshot(): Snapshot | null {
  try {
    const raw = localStorage.getItem(CACHE_KEY);
    return raw ? (JSON.parse(raw) as Snapshot) : null;
  } catch {
    return null;
  }
}

export function saveSnapshot(summary: Summary, exceptions: ExceptionItem[]) {
  const payload: Snapshot = {
    summary,
    exceptions,
    savedAt: new Date().toISOString(),
  };
  localStorage.setItem(CACHE_KEY, JSON.stringify(payload));
}

async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(path, init);
  if (!res.ok) {
    throw new Error(`${res.status} ${res.statusText}`);
  }
  return res.json() as Promise<T>;
}

export async function checkHealth(): Promise<boolean> {
  try {
    await api<{ status: string }>("/health");
    return true;
  } catch {
    return false;
  }
}

export function fetchSummary() {
  return api<Summary>("/stats/summary");
}

export function fetchExceptions(city?: string) {
  const q = city ? `?city=${encodeURIComponent(city)}` : "";
  return api<ExceptionItem[]>(`/deliveries/exceptions${q}`);
}

export function fetchDelivery(id: string) {
  return api<Delivery>(`/deliveries/${id}`);
}

export function draftReply(id: string, tone: "neutral" | "apologetic") {
  return api<{ text: string; tone: string }>(`/deliveries/${id}/draft-reply`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ tone }),
  });
}

export async function uploadCsv(file: File): Promise<number> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch("/ingest/csv", { method: "POST", body: form });
  if (!res.ok) throw new Error("Upload failed");
  const body = (await res.json()) as { count: number };
  return body.count;
}

export const REASON_LABELS: Record<string, string> = {
  delayed: "Delayed",
  at_risk: "At risk",
  stuck: "Stuck",
  enquiry_waiting: "Customer waiting",
};