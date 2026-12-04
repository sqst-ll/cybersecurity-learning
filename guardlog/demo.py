"""可重复生成的模拟日志，使用文档示例 IP，不包含真实账号或密码。"""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path


def build_demo() -> list[dict]:
    base = datetime(2026, 1, 15, 9, 0, tzinfo=timezone.utc)
    events = []

    def add(seconds: int, kind: str, src_ip: str, **extra) -> None:
        events.append({"timestamp": (base + timedelta(seconds=seconds)).isoformat(),
                       "kind": kind, "src_ip": src_ip, **extra})

    for index in range(8):
        add(index * 60, "auth", f"192.0.2.{index + 10}",
            user=f"student{index + 1}", outcome="success")
    for index, path in enumerate(["/", "/about", "/products", "/help"]):
        add(index * 25, "http", "192.0.2.30", method="GET", path=path, status=200)
    for index in range(6):
        add(60 + index * 20, "auth", "198.51.100.23", user="admin", outcome="failure")
    add(190, "auth", "198.51.100.23", user="admin", outcome="success")
    add(220, "auth", "192.0.2.50", user="alice", outcome="failure")
    add(235, "auth", "192.0.2.50", user="alice", outcome="success")
    for index, path in enumerate([
        "/admin", "/login", "/backup", "/old", "/test", "/console",
        "/manager", "/api", "/debug", "/staging", "/temp", "/archive",
    ]):
        add(300 + index * 3, "http", "203.0.113.80", method="GET", path=path, status=404)
    for index, path in enumerate(["/.env", "/.git/config", "/%2e%2e/etc/passwd"]):
        add(380 + index * 5, "http", "198.51.100.44", method="GET", path=path, status=403)
    return sorted(events, key=lambda event: event["timestamp"])


def write_demo(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(event, ensure_ascii=False) + "\n"
                            for event in build_demo()), encoding="utf-8")
