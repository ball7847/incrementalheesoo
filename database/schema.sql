PRAGMA foreign_keys = ON;
PRAGMA user_version = 1;
PRAGMA application_id = 1229804100;

CREATE TABLE games (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    payload TEXT NOT NULL
);

CREATE TABLE deployment_files (
    id TEXT PRIMARY KEY,
    game_id TEXT NOT NULL REFERENCES games(id),
    status TEXT NOT NULL,
    sha256 TEXT,
    url TEXT NOT NULL,
    payload TEXT NOT NULL
);

CREATE TABLE versions (
    game_id TEXT NOT NULL REFERENCES games(id),
    version_id TEXT NOT NULL,
    PRIMARY KEY (game_id, version_id)
);

CREATE TABLE records (
    game_id TEXT NOT NULL,
    version_id TEXT NOT NULL,
    id TEXT NOT NULL,
    kind TEXT NOT NULL,
    status TEXT NOT NULL,
    basis TEXT NOT NULL,
    name_original TEXT NOT NULL,
    name_ko TEXT,
    manifest TEXT NOT NULL,
    payload TEXT NOT NULL,
    PRIMARY KEY (game_id, version_id, id),
    FOREIGN KEY (game_id, version_id) REFERENCES versions(game_id, version_id)
);

CREATE INDEX records_kind ON records(kind, game_id, version_id);
CREATE INDEX records_status ON records(status, game_id, version_id);

CREATE TABLE evidence (
    game_id TEXT NOT NULL,
    version_id TEXT NOT NULL,
    record_id TEXT NOT NULL,
    position INTEGER NOT NULL,
    method TEXT NOT NULL,
    url TEXT NOT NULL,
    sha256 TEXT,
    source_commit TEXT,
    source_path TEXT,
    locator TEXT,
    payload TEXT NOT NULL,
    PRIMARY KEY (game_id, version_id, record_id, position),
    FOREIGN KEY (game_id, version_id, record_id) REFERENCES records(game_id, version_id, id)
);

CREATE TABLE relationships (
    game_id TEXT NOT NULL,
    version_id TEXT NOT NULL,
    record_id TEXT NOT NULL,
    position INTEGER NOT NULL,
    relation TEXT NOT NULL,
    target_id TEXT NOT NULL,
    condition TEXT,
    PRIMARY KEY (game_id, version_id, record_id, position),
    FOREIGN KEY (game_id, version_id, record_id) REFERENCES records(game_id, version_id, id)
);

CREATE VIEW unresolved_relationships AS
SELECT relationships.*
FROM relationships
LEFT JOIN records target ON target.game_id = relationships.game_id
    AND target.version_id = relationships.version_id
    AND target.id = relationships.target_id
WHERE target.id IS NULL;

CREATE TABLE inventories (
    manifest TEXT PRIMARY KEY,
    game_id TEXT NOT NULL REFERENCES games(id),
    version_id TEXT,
    candidate_count INTEGER NOT NULL,
    payload TEXT NOT NULL
);

CREATE TABLE inventory_candidates (
    manifest TEXT NOT NULL REFERENCES inventories(manifest),
    position INTEGER NOT NULL,
    id TEXT,
    kind TEXT,
    status TEXT,
    payload TEXT NOT NULL,
    PRIMARY KEY (manifest, position),
    UNIQUE (manifest, id)
);
