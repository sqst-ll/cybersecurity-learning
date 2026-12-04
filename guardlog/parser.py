"""将 JSONL 转成经过校验的事件。这里只接受项目规定的格式。"""

import ipaddress
import json
from collections.abc import Iterable
from datetime import datetime, timezone
from pathlib import Path

from .models import Event


class LogFormatError(ValueError):
    """带有输入行号的、面向使用者的格式错误。"""


def _string(data: dict, name: str) -> str:
    value = data.get(name)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} 必须是非空字符串")
    return value


def parse_event(data: object, line_number: int) -> Event:
    if not isinstance(data, dict):
        raise ValueError("每行必须是 JSON 对象")
    timestamp = datetime.fromisoformat(_string(data, "timestamp").replace("Z", "+00:00"))
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise ValueError("timestamp 必须包含时区，例如 +08:00 或 Z")
    timestamp = timestamp.astimezone(timezone.utc)
    src_ip = str(ipaddress.ip_address(_string(data, "src_ip")))
    kind = _string(data, "kind")
    if kind == "auth":
        outcome = _string(data, "outcome")
        if outcome not in {"success", "failure"}:
            raise ValueError("outcome 必须是 success 或 failure")
        return Event(line_number, timestamp, kind, src_ip,
                     user=_string(data, "user"), outcome=outcome)
    if kind == "http":
        status = data.get("status")
        if type(status) is not int or not 100 <= status <= 599:
            raise ValueError("status 必须是 100 到 599 之间的整数")
        path = _string(data, "path")
        if not path.startswith("/"):
            raise ValueError("path 必须是以 / 开头的请求路径")
        return Event(line_number, timestamp, kind, src_ip,
                     method=_string(data, "method").upper(), path=path, status=status)
    raise ValueError("kind 必须是 auth 或 http")


def parse_lines(lines: Iterable[str]) -> list[Event]:
    events = []
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            events.append(parse_event(json.loads(line), line_number))
        except (ValueError, TypeError, OverflowError) as exc:
            raise LogFormatError(f"第 {line_number} 行格式错误：{exc}") from exc
    if not events:
        raise LogFormatError("输入文件没有有效事件")
    # 先排序，所以乱序输入不会改变检测结果；相同时间保持输入行号顺序。
    return sorted(events, key=lambda event: (event.timestamp, event.id))


def load_events(path: Path) -> list[Event]:
    with path.open(encoding="utf-8-sig") as handle:
        return parse_lines(handle)
