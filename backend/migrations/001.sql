BEGIN;
CREATE TABLE resources (
 id TEXT PRIMARY KEY CHECK(length(id)=64), title TEXT NOT NULL,
 category TEXT NOT NULL, mime TEXT NOT NULL, attribution TEXT NOT NULL,
 source TEXT, size INTEGER NOT NULL CHECK(size>=0), priority INTEGER DEFAULT 1,
 pinned INTEGER DEFAULT 0, status TEXT NOT NULL DEFAULT 'available'
 CHECK(status IN ('available','queued','active','paused','failed','ready','cancelled')),
 progress INTEGER DEFAULT 0, error TEXT, attempts INTEGER DEFAULT 0,
 retry REAL DEFAULT 0, last_turn REAL DEFAULT -1, stored REAL DEFAULT 0,
 used REAL DEFAULT 0, hits INTEGER DEFAULT 0, reason TEXT DEFAULT ''
);
CREATE TABLE requests (
 id TEXT PRIMARY KEY, resource TEXT REFERENCES resources(id) NOT NULL,
 client TEXT NOT NULL, created REAL NOT NULL, deadline REAL, done REAL, cancelled REAL
);
CREATE UNIQUE INDEX pending ON requests(resource,client) WHERE done IS NULL AND cancelled IS NULL;
CREATE INDEX request_time ON requests(created);
CREATE TABLE samples (
 id INTEGER PRIMARY KEY, resource TEXT REFERENCES resources(id), at REAL NOT NULL,
 bytes INTEGER NOT NULL, seconds REAL NOT NULL, latency REAL, result TEXT NOT NULL
);
CREATE TABLE settings(id INTEGER PRIMARY KEY CHECK(id=1), config TEXT NOT NULL);
CREATE TABLE metrics(key TEXT PRIMARY KEY, value INTEGER NOT NULL);
CREATE VIRTUAL TABLE pages USING fts5(resource UNINDEXED,page UNINDEXED,body);
PRAGMA user_version=1;
COMMIT;
