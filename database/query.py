"""출처와 게임별 연구 JSON에서 통합 SQLite 색인을 구축하고 조회한다."""
import argparse
from contextlib import closing
from html import escape
import json
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import NamedTemporaryFile

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
APPLICATION_ID = 1229804100
LOCAL_SCHEMA = Path(__file__).with_name("schema.sql")


def load_json(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def insert_records(connection, path, root, game_id, validator):
    manifest = path.relative_to(root).as_posix()
    records = load_json(path)
    if not isinstance(records, list):
        raise ValueError(f"{manifest}: 레코드 배열이 필요합니다")
    for position, record in enumerate(records):
        error = next(validator.iter_errors(record), None)
        if error:
            raise ValueError(f"{manifest}[{position}] {error.json_path}: {error.message}")
        if record["game_id"] != game_id or not record["id"].startswith(game_id + "/"):
            raise ValueError(f"{manifest}[{position}]: 경로와 게임 ID가 다릅니다")
        version = record["version_id"]
        key = (game_id, version, record["id"])
        connection.execute("INSERT OR IGNORE INTO versions VALUES (?, ?)", key[:2])
        connection.execute(
            "INSERT INTO records VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (*key, record["kind"], record["status"], record["basis"], record["name"]["original"],
             record["name"].get("ko"), manifest, encode(record)),
        )
        connection.executemany(
            "INSERT INTO evidence VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ((*key, i, item["method"], item["url"], item.get("sha256"), item.get("commit"),
              item.get("path"), item.get("locator"), encode(item))
             for i, item in enumerate(record["evidence"])),
        )
        connection.executemany(
            "INSERT INTO relationships VALUES (?, ?, ?, ?, ?, ?, ?)",
            ((*key, i, link["relation"], link["target_id"], link.get("condition"))
             for i, link in enumerate(record.get("links", []))),
        )


def insert_inventory(connection, path, root, game_id):
    manifest = path.relative_to(root).as_posix()
    inventory = load_json(path)
    if isinstance(inventory, list):
        inventory = {"candidates": inventory}
    if not isinstance(inventory, dict):
        raise ValueError(f"{manifest}: 인벤토리 객체 또는 후보 배열이 필요합니다")
    if inventory.get("game_id", game_id) != game_id:
        raise ValueError(f"{manifest}: 경로와 게임 ID가 다릅니다")
    candidates = inventory.get("candidates")
    if not isinstance(candidates, list) or any(not isinstance(item, dict) for item in candidates):
        raise ValueError(f"{manifest}: 객체로 이루어진 candidates 배열이 필요합니다")
    versions = {item["version_id"] for item in candidates if "version_id" in item}
    if "version_id" in inventory:
        versions.add(inventory["version_id"])
    versions.discard(None)
    if len(versions) > 1 or any(not isinstance(version, str) or not version for version in versions):
        raise ValueError(f"{manifest}: 단일 버전 인벤토리가 필요합니다")
    version_id = next(iter(versions), None)
    if any(item.get("game_id", game_id) != game_id for item in candidates):
        raise ValueError(f"{manifest}: 후보의 게임 ID가 다릅니다")
    if version_id:
        connection.execute("INSERT OR IGNORE INTO versions VALUES (?, ?)", (game_id, version_id))
    connection.execute(
        "INSERT INTO inventories VALUES (?, ?, ?, ?, ?)",
        (manifest, game_id, version_id, len(candidates), encode(inventory)),
    )
    connection.executemany(
        "INSERT INTO inventory_candidates VALUES (?, ?, ?, ?, ?, ?)",
        ((manifest, i, candidate.get("id"), candidate.get("kind"), candidate.get("status"),
          encode(candidate)) for i, candidate in enumerate(candidates)),
    )


def populate(connection, root):
    connection.executescript(LOCAL_SCHEMA.read_text(encoding="utf-8"))
    validator = Draft202012Validator(
        load_json(root / "schemas/record.schema.json"), format_checker=FormatChecker()
    )
    games = load_json(root / "sources/games.json")
    deployments = load_json(root / "sources/deployment-evidence.json")
    game_ids = {game["id"] for game in games}
    with connection:
        connection.executemany(
            "INSERT INTO games VALUES (?, ?, ?)",
            ((game["id"], game["name"], encode(game)) for game in games),
        )
        connection.executemany(
            "INSERT INTO deployment_files VALUES (?, ?, ?, ?, ?, ?)",
            ((row["id"], row["game_id"], row["status"], row["sha256"], row["url"], encode(row))
             for row in deployments),
        )
        data_dir = root / "games"
        for name, parser in (
            ("records.json", insert_records),
            ("formulas.json", insert_records),
            ("cost-records.json", insert_records),
            ("achievement-records.json", insert_records),
            ("declaration-records.json", insert_records),
            ("state-records.json", insert_records),
            ("purchase-records.json", insert_records),
            ("inventory.json", insert_inventory),
        ):
            for path in sorted(data_dir.glob(f"**/{name}")):
                game_id = path.relative_to(data_dir).parts[0]
                if game_id not in game_ids:
                    raise ValueError(f"{path.relative_to(root)}: 등록되지 않은 게임 {game_id}")
                if parser is insert_records:
                    parser(connection, path, root, game_id, validator)
                else:
                    parser(connection, path, root, game_id)


def build_index(root, destination):
    """파생 인덱스를 새 임시 파일에서 검증한 뒤 원자적으로 교체한다."""
    destination = destination.resolve()
    if destination.suffix not in {".sqlite", ".sqlite3", ".db"}:
        raise ValueError("대상은 .sqlite, .sqlite3 또는 .db 파일이어야 합니다")
    if destination.exists():
        with closing(connect_existing(destination)) as old:
            if old.execute("PRAGMA application_id").fetchone()[0] != APPLICATION_ID:
                raise ValueError("기존 파일은 이 프로젝트의 파생 색인이 아닙니다")
    with NamedTemporaryFile(dir=destination.parent, suffix=".sqlite", delete=False) as temporary:
        staging = Path(temporary.name)
    try:
        with closing(sqlite3.connect(staging)) as connection:
            populate(connection, root)
            if connection.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("SQLite 무결성 검사에 실패했습니다")
        os.replace(staging, destination)
    finally:
        staging.unlink(missing_ok=True)


def connect_existing(path):
    return sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)


def payloads(connection, statement, parameters=()):
    return [json.loads(row[0]) for row in connection.execute(statement, parameters)]


def find_records(connection, game=None, version=None, kind=None, status=None, search=None):
    conditions = []
    parameters = []
    for column, value in (("game_id", game), ("version_id", version), ("kind", kind), ("status", status)):
        if value is not None:
            conditions.append(f"{column} = ?")
            parameters.append(value)
    if search is not None:
        connection.create_function("casefold", 1, str.casefold, deterministic=True)
        conditions.append("INSTR(casefold(payload), ?) > 0")
        parameters.append(search.casefold())
    where = "WHERE " + " AND ".join(conditions) if conditions else ""
    return payloads(
        connection,
        f"SELECT payload FROM records {where} ORDER BY game_id, version_id, kind, id",
        parameters,
    )


def find_candidates(connection, game=None, version=None, kind=None, status=None, search=None):
    connection.create_function("casefold", 1, str.casefold, deterministic=True)
    rows = connection.execute(
        "SELECT i.game_id, i.version_id, i.manifest, c.payload FROM inventories i "
        "JOIN inventory_candidates c ON i.manifest = c.manifest "
        "WHERE (? IS NULL OR i.game_id = ?) AND (? IS NULL OR i.version_id = ?) "
        "AND (? IS NULL OR c.kind = ?) AND (? IS NULL OR c.status = ?) "
        "AND (? IS NULL OR INSTR(casefold(c.payload), ?) > 0) "
        "ORDER BY i.game_id, i.manifest, c.position",
        (game, game, version, version, kind, kind, status, status,
         search, search.casefold() if search is not None else None),
    )
    return [
        {"game_id": game_id, "version_id": version_id, "manifest": manifest, "candidate": json.loads(payload)}
        for game_id, version_id, manifest, payload in rows
    ]


def find_relationships(connection, game, version=None):
    cursor = connection.execute(
        "SELECT edge.game_id, edge.version_id, edge.record_id, source.name_original AS source_name, "
        "edge.relation, edge.target_id, target.name_original AS target_name, edge.condition "
        "FROM relationships edge JOIN records source "
        "ON source.game_id = edge.game_id AND source.version_id = edge.version_id AND source.id = edge.record_id "
        "LEFT JOIN records target "
        "ON target.game_id = edge.game_id AND target.version_id = edge.version_id AND target.id = edge.target_id "
        "WHERE edge.game_id = ? AND (? IS NULL OR edge.version_id = ?) "
        "ORDER BY edge.version_id, edge.record_id, edge.position",
        (game, version, version),
    )
    columns = [item[0] for item in cursor.description]
    return [dict(zip(columns, row)) for row in cursor]


def format_mermaid(relationships):
    nodes = {}
    edges = []
    for edge in relationships:
        source_key = (edge["version_id"], edge["record_id"])
        target_key = (edge["version_id"], edge["target_id"])
        nodes[source_key] = edge["source_name"]
        nodes[target_key] = edge["target_name"]
        edges.append((source_key, edge["relation"], target_key))
    index = {key: f"node{ordinal}" for ordinal, key in enumerate(nodes)}
    lines = ["flowchart LR"]
    for key, name in nodes.items():
        label = escape(f"{name or key[1]} ({key[0]})".replace("\n", " "), quote=True)
        lines.append(f'    {index[key]}["{label}"]')
        if name is None:
            lines.append(f"    class {index[key]} unresolved")
    lines.extend(f"    {index[src]} -->|{relation}| {index[tgt]}" for src, relation, tgt in edges)
    lines.append("    classDef unresolved stroke-dasharray: 5 5")
    return "\n".join(lines)


def inventory_audit(connection, game_id):
    result = []
    for path, version, count, payload in connection.execute(
        "SELECT manifest, version_id, candidate_count, payload FROM inventories "
        "WHERE game_id = ? ORDER BY manifest", (game_id,),
    ):
        data = json.loads(payload)
        by_status = dict(connection.execute(
            "SELECT COALESCE(status, '미표기'), COUNT(*) FROM inventory_candidates "
            "WHERE manifest = ? GROUP BY COALESCE(status, '미표기')", (path,),
        ))
        by_analysis_detail = dict(connection.execute(
            "SELECT detail, COUNT(*) FROM (SELECT CASE "
            "WHEN json_type(payload, '$.detail') = 'text' THEN json_extract(payload, '$.detail') "
            "WHEN json_type(payload, '$.coverage') = 'text' THEN json_extract(payload, '$.coverage') "
            "ELSE '미표기' END AS detail FROM inventory_candidates WHERE manifest = ?) "
            "GROUP BY detail", (path,),
        ))
        identifiable, mapped, verified = connection.execute(
            "SELECT COUNT(c.id), COUNT(r.id), COUNT(CASE WHEN r.status = 'VERIFIED' THEN 1 END) "
            "FROM inventory_candidates c LEFT JOIN records r "
            "ON r.game_id = ? AND r.version_id = ? AND r.id = c.id WHERE c.manifest = ?",
            (game_id, version, path),
        ).fetchone()
        population = None
        if (version and data.get("coverage_complete") is True
                and count == data.get("total_content") == identifiable):
            population = count
        result.append({
            "manifest": path,
            "version_id": version,
            "candidate_count": count,
            "candidate_status_counts": by_status,
            "candidate_analysis_detail_counts": by_analysis_detail,
            "candidate_ids_linked_to_records": mapped,
            "candidate_ids_linked_to_verified_records": verified,
            "confirmed_content_total": population,
            "verified_fraction": verified / population if population else None,
        })
    return result


def audit(connection, game=None):
    games = payloads(
        connection, "SELECT payload FROM games WHERE (? IS NULL OR id = ?) ORDER BY id", (game, game)
    )
    result = []
    for metadata in games:
        game_id = metadata["id"]
        deployment = dict(connection.execute(
            "SELECT status, COUNT(*) FROM deployment_files WHERE game_id = ? GROUP BY status",
            (game_id,),
        ))
        inventories = inventory_audit(connection, game_id)
        versions = []
        for (version_id,) in connection.execute(
            "SELECT version_id FROM versions WHERE game_id = ? ORDER BY version_id", (game_id,)
        ):
            key = (game_id, version_id)
            by_kind = dict(connection.execute(
                "SELECT kind, COUNT(*) FROM records WHERE game_id = ? AND version_id = ? GROUP BY kind",
                key,
            ))
            by_status = dict(connection.execute(
                "SELECT status, COUNT(*) FROM records WHERE game_id = ? AND version_id = ? GROUP BY status",
                key,
            ))
            runtime_evidence_records = connection.execute(
                "SELECT COUNT(DISTINCT record_id) FROM evidence "
                "WHERE game_id = ? AND version_id = ? AND method = 'runtime_observation'",
                key,
            ).fetchone()[0]
            formulas_with_test_metadata = connection.execute(
                "SELECT COUNT(*) FROM records WHERE game_id = ? AND version_id = ? AND kind = 'formula' "
                "AND json_type(payload, '$.data.verification') NOT IN ('null', 'false')",
                key,
            ).fetchone()[0]
            unresolved_cursor = connection.execute(
                "SELECT record_id, relation, target_id FROM unresolved_relationships "
                "WHERE game_id = ? AND version_id = ? ORDER BY record_id, position", key,
            )
            unresolved = [dict(zip(("record_id", "relation", "target_id"), row)) for row in unresolved_cursor]
            versions.append({
                "version_id": version_id,
                "record_count": sum(by_kind.values()),
                "by_kind": by_kind,
                "by_status": by_status,
                "runtime_evidence_records": runtime_evidence_records,
                "formulas_with_test_metadata": formulas_with_test_metadata,
                "unresolved_relationships": unresolved,
            })
        result.append({
            "game_id": game_id,
            "deployment_by_status": deployment,
            "inventories": inventories,
            "versions": versions,
            "initial_survey_content_total": metadata.get("content_total"),
        })
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="연구 저장소 루트")
    parser.add_argument("--index", type=Path, help="기존 SQLite 색인을 읽기 전용으로 열기")
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="파생 SQLite 색인 생성")
    build.add_argument("destination", type=Path)
    for name in ("games", "deployment", "audit", "inventory", "candidates", "records"):
        sub = commands.add_parser(name)
        sub.add_argument("--game", help="게임 ID")
        if name in ("records", "candidates"):
            sub.add_argument("--version")
            sub.add_argument("--kind")
            sub.add_argument("--status")
            sub.add_argument("--search")
    graph = commands.add_parser("relationships", help="레코드 관계를 JSON 또는 Mermaid로 내보내기")
    graph.add_argument("--game", required=True)
    graph.add_argument("--version")
    graph.add_argument("--format", choices=("json", "mermaid"), default="json")
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            if args.index:
                parser.error("build에는 --index가 필요하지 않습니다")
            build_index(args.root, args.destination)
            return 0
        with closing(connect_existing(args.index) if args.index else sqlite3.connect(":memory:")) as connection:
            if args.index is None:
                populate(connection, args.root)
            if args.game and not connection.execute("SELECT 1 FROM games WHERE id = ?", (args.game,)).fetchone():
                parser.error(f"등록되지 않은 게임 ID {args.game}")
            if args.command == "records":
                result = find_records(connection, args.game, args.version, args.kind, args.status, args.search)
            elif args.command == "candidates":
                result = find_candidates(connection, args.game, args.version, args.kind, args.status, args.search)
            elif args.command == "relationships":
                result = find_relationships(connection, args.game, args.version)
                if args.format == "mermaid":
                    print(format_mermaid(result))
                    return 0
            elif args.command == "audit":
                result = audit(connection, args.game)
            elif args.command == "games":
                result = payloads(
                    connection, "SELECT payload FROM games WHERE (? IS NULL OR id = ?) ORDER BY id",
                    (args.game, args.game),
                )
            else:
                table = "deployment_files" if args.command == "deployment" else "inventories"
                key = "id" if args.command == "deployment" else "manifest"
                result = payloads(
                    connection,
                    f"SELECT payload FROM {table} WHERE (? IS NULL OR game_id = ?) ORDER BY {key}",
                    (args.game, args.game),
                )
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, sqlite3.Error, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
