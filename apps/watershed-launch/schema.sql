CREATE TABLE watershed_runs (
  id TEXT PRIMARY KEY NOT NULL,
  payload TEXT NOT NULL,
  fingerprint TEXT NOT NULL,
  created_at TEXT NOT NULL,
  status TEXT NOT NULL,
  attempt INTEGER NOT NULL DEFAULT 1 CHECK (attempt > 0),
  started_at TEXT NOT NULL,
  receipt TEXT NOT NULL,
  held_micro_usd INTEGER NOT NULL DEFAULT 0 CHECK (held_micro_usd >= 0),
  estimated_micro_usd INTEGER NOT NULL DEFAULT 0 CHECK (estimated_micro_usd >= 0)
);
