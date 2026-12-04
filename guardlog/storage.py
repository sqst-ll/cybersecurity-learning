"""使用参数化 SQL，把每次分析和对应证据保存在 SQLite 中。"""

import json
import sqlite3
from pathlib import Path

from .models import Alert, Event


SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    source_name TEXT NOT NULL,
    source_sha256 TEXT NOT NULL,
    settings_json TEXT NOT NULL,
    event_count INTEGER NOT NULL,
    alert_count INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
    run_id INTEGER NOT NULL REFERENCES runs(id),
    event_id INTEGER NOT NULL,
    timestamp TEXT NOT NULL,
    kind TEXT NOT NULL,
    src_ip TEXT NOT NULL,
    data_json TEXT NOT NULL,
    PRIMARY KEY (run_id, event_id)
);
CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY,
    run_id INTEGER NOT NULL REFERENCES runs(id),
    rule_id TEXT NOT NULL,
    severity TEXT NOT NULL,
    src_ip TEXT NOT NULL,
    data_json TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_events_source ON events(run_id, src_ip);
CREATE INDEX IF NOT EXISTS idx_alerts_run ON alerts(run_id);
"""


def save_run(db_path: Path, metadata: dict, events: list[Event], alerts: list[Alert]) -> int:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)
        # 一个事务中写入本次分析，插入失败时不会留下半套记录。
        with connection:
            cursor = connection.execute(
                "INSERT INTO runs (created_at, source_name, source_sha256, settings_json, "
                "event_count, alert_count) VALUES (?, ?, ?, ?, ?, ?)",
                (metadata["generated_at"], metadata["source_name"], metadata["source_sha256"],
                 json.dumps(metadata["settings"]), len(events), len(alerts)))
            run_id = cursor.lastrowid
            connection.executemany(
                "INSERT INTO events VALUES (?, ?, ?, ?, ?, ?)",
                [(run_id, event.id, event.timestamp.isoformat(), event.kind, event.src_ip,
                  json.dumps(event.to_dict(), ensure_ascii=False)) for event in events])
            connection.executemany(
                "INSERT INTO alerts (run_id, rule_id, severity, src_ip, data_json) "
                "VALUES (?, ?, ?, ?, ?)",
                [(run_id, alert.rule_id, alert.severity, alert.src_ip,
                  json.dumps(alert.to_dict(), ensure_ascii=False)) for alert in alerts])
        return run_id
    finally:
        connection.close()


def list_runs(db_path: Path, limit: int = 10) -> list[dict]:
    # mode=ro 避免 history 拼错路径时意外创建空数据库。
    connection = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    try:
        rows = connection.execute(
            "SELECT id, created_at, source_name, event_count, alert_count "
            "FROM runs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()
