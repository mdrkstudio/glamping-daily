CREATE TABLE IF NOT EXISTS leads (
    source TEXT NOT NULL,
    id TEXT NOT NULL,
    at TEXT NOT NULL,
    visit TEXT,
    PRIMARY KEY (source, id)
);

CREATE TABLE IF NOT EXISTS visits (
    id TEXT PRIMARY KEY NOT NULL,
    at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bookings (
    id TEXT PRIMARY KEY NOT NULL,
    source TEXT NOT NULL,
    lead TEXT NOT NULL,
    nights INTEGER NOT NULL CHECK (nights > 0 AND typeof(nights) = 'integer'),
    at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS payments (
    id TEXT PRIMARY KEY NOT NULL,
    booking TEXT NOT NULL,
    at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS cancellations (
    booking TEXT PRIMARY KEY NOT NULL,
    at TEXT NOT NULL
);

CREATE VIEW IF NOT EXISTS lead_visits AS
SELECT l.*, v.at AS visited_at
FROM leads l LEFT JOIN visits v ON v.id = l.visit;
