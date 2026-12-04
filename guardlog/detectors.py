"""防守侧检测规则：只分析已提供的日志，不进行网络请求。"""

import re
from collections import defaultdict, deque
from urllib.parse import unquote

from .config import Settings
from .models import Alert, Event


def _alert(rule_id: str, severity: str, title: str, events: list[Event],
           subject: str, explanation: str, recommendation: str) -> Alert:
    return Alert(rule_id, severity, title, events[0].src_ip, subject,
                 events[0].timestamp, events[-1].timestamp,
                 tuple(event.id for event in events), explanation, recommendation)


def _expire(queue: deque, now, seconds: int) -> None:
    # 窗口含起止边界：恰好相差 seconds 秒的事件仍在窗口内。
    while queue and (now - queue[0].timestamp).total_seconds() > seconds:
        queue.popleft()


def detect_auth(events: list[Event], settings: Settings) -> list[Alert]:
    failures = defaultdict(deque)
    brute_active = set()
    alerts = []
    for event in events:
        if event.kind != "auth":
            continue
        key = (event.src_ip, event.user)
        queue = failures[key]
        _expire(queue, event.timestamp, settings.success_window_seconds)
        recent = [item for item in queue if
                  (event.timestamp - item.timestamp).total_seconds()
                  <= settings.failure_window_seconds]
        if len(recent) < settings.failure_threshold:
            brute_active.discard(key)
        if event.outcome == "failure":
            queue.append(event)
            recent.append(event)
            if len(recent) >= settings.failure_threshold and key not in brute_active:
                alerts.append(_alert(
                    "AUTH_FAILURE_BURST", "medium", "疑似暴力破解", recent, event.user,
                    f"同一 IP 对同一账户在 {settings.failure_window_seconds} 秒内"
                    f"发生 {len(recent)} 次登录失败。",
                    "核查账户登录记录；结合业务情况配置限速、MFA 和失败锁定策略。"))
                brute_active.add(key)
        else:
            if len(queue) >= settings.failure_threshold:
                evidence = list(queue) + [event]
                alerts.append(_alert(
                    "AUTH_SUCCESS_AFTER_FAILURES", "high", "连续失败后登录成功", evidence,
                    event.user,
                    f"同一 IP、账户在 {settings.success_window_seconds} 秒内有"
                    f" {len(queue)} 次失败，随后登录成功；需要核实是否为本人操作。",
                    "核查设备和会话；若确认异常，撤销会话、重置凭据并启用 MFA。"))
            queue.clear()
            brute_active.discard(key)
    return alerts


def normalize_path(path: str) -> str:
    # 演示有限次数 URL 解码；这不是完整的 WAF 规范化实现。
    value = path.partition("?")[0].partition("#")[0]
    for _ in range(2):
        decoded = unquote(value)
        if decoded == value:
            break
        value = decoded
    return value.replace("\\", "/").casefold()


def sensitive_reason(path: str) -> str | None:
    path = normalize_path(path)
    if ".." in path.split("/"):
        return "包含父目录跳转片段"
    if re.search(r"(?:^|/)(?:\.env(?:\.[^/]*)?|\.git|\.svn)(?:/|$)", path):
        return "尝试访问环境配置或版本控制目录"
    if path in {"/etc/passwd", "/etc/shadow", "/windows/win.ini"}:
        return "尝试访问操作系统敏感文件"
    return None


def detect_http(events: list[Event], settings: Settings) -> list[Alert]:
    windows = defaultdict(deque)
    scan_active = set()
    sensitive_groups = defaultdict(list)
    alerts = []
    for event in events:
        if event.kind != "http":
            continue
        reason = sensitive_reason(event.path)
        if reason:
            sensitive_groups[(event.src_ip, reason)].append(event)
        queue = windows[event.src_ip]
        _expire(queue, event.timestamp, settings.scan_window_seconds)
        distinct_before = {normalize_path(item.path) for item in queue}
        if len(distinct_before) < settings.scan_threshold:
            scan_active.discard(event.src_ip)
        queue.append(event)
        distinct_paths = {normalize_path(item.path) for item in queue}
        if len(distinct_paths) >= settings.scan_threshold and event.src_ip not in scan_active:
            alerts.append(_alert(
                "HTTP_PATH_SCAN", "medium", "疑似路径扫描", list(queue), "HTTP 路径",
                f"同一 IP 在 {settings.scan_window_seconds} 秒内访问"
                f" {len(distinct_paths)} 个不同路径；高频正常访问也可能触发。",
                "检查请求来源、状态码和业务用途，确认后再设置访问速率限制。"))
            scan_active.add(event.src_ip)
    for (_, reason), group in sensitive_groups.items():
        # 按本次分析中的 IP、原因聚合；证据保留所有请求状态码。
        alerts.append(_alert(
            "HTTP_SENSITIVE_PATH", "medium", "敏感路径访问", group, "HTTP 路径",
            f"{reason}，共 {len(group)} 次请求。状态码 200 也不能单独证明文件泄露。",
            "确认响应实际内容；检查敏感文件是否进入发布目录，并修复访问控制。"))
    return alerts


def detect(events: list[Event], settings: Settings) -> list[Alert]:
    ordered = sorted(events, key=lambda event: (event.timestamp, event.id))
    alerts = detect_auth(ordered, settings) + detect_http(ordered, settings)
    return sorted(alerts, key=lambda alert: (alert.last_seen, alert.rule_id, alert.src_ip))
