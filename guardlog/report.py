"""生成离线 HTML 和 JSON 报告。所有日志文字均进行 HTML 转义。"""

import json
from collections import Counter
from html import escape
from pathlib import Path

from .models import Alert, Event


def build_report(metadata: dict, events: list[Event], alerts: list[Alert]) -> dict:
    by_id = {event.id: event for event in events}
    counts = Counter(alert.severity for alert in alerts)
    return {
        **metadata,
        "summary": {
            "event_count": len(events),
            "auth_count": sum(event.kind == "auth" for event in events),
            "http_count": sum(event.kind == "http" for event in events),
            "source_ip_count": len({event.src_ip for event in events}),
            "alert_count": len(alerts),
            "high_count": counts["high"],
            "medium_count": counts["medium"],
            "first_seen": min(event.timestamp for event in events).isoformat(),
            "last_seen": max(event.timestamp for event in events).isoformat(),
        },
        "alerts": [
            {**alert.to_dict(), "evidence": [by_id[event_id].to_dict()
                                           for event_id in alert.evidence_ids]}
            for alert in alerts
        ],
    }


def _e(value) -> str:
    return escape(str(value), quote=True)


def render_html(report: dict) -> str:
    summary = report["summary"]
    cards = []
    for number, alert in enumerate(report["alerts"], start=1):
        rows = []
        for event in alert["evidence"]:
            detail = (f"账户 {event['user']} · {event['outcome']}" if event["kind"] == "auth"
                      else f"{event['method']} {event['path']} · HTTP {event['status']}")
            rows.append(f"<tr><td>{event['id']}</td><td>{_e(event['timestamp'])}</td>"
                        f"<td>{_e(event['src_ip'])}</td><td>{_e(detail)}</td></tr>")
        severity = "high" if alert["severity"] == "high" else "medium"
        level = "高" if severity == "high" else "中"
        cards.append(f"""
        <article class="alert" id="alert-{number}">
          <div class="alert-heading"><span class="badge {severity}">{level}优先级</span>
            <h3>{_e(alert['title'])}</h3><span class="rule">{_e(alert['rule_id'])}</span></div>
          <p class="source">{_e(alert['src_ip'])} <span>／ {_e(alert['subject'])}</span></p>
          <p>{_e(alert['explanation'])}</p>
          <p class="action"><strong>排查建议</strong> {_e(alert['recommendation'])}</p>
          <details><summary>查看 {len(alert['evidence'])} 条证据与时间线</summary>
            <div class="table-wrap"><table><thead><tr><th>原始行号</th><th>时间（UTC）</th>
            <th>来源 IP</th><th>事件</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
          </details>
        </article>""")
    alerts_html = "".join(cards) or '<div class="empty">本次未触发规则。可对照检测覆盖范围继续检查。</div>'
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>GuardLog 安全分析报告</title>
<style>
:root{{color-scheme:light;--ink:#16302e;--muted:#536b68;--line:#d9e4df;--green:#176351}}
*{{box-sizing:border-box}}body{{margin:0;background:#f2f5f0;color:var(--ink);font:15px/1.75 "Microsoft YaHei",system-ui,sans-serif}}
main{{max-width:1120px;margin:0 auto;padding:48px 24px 60px}}header{{border-top:5px solid var(--green);padding-top:25px}}
.brand{{font-size:13px;letter-spacing:3px;font-weight:700;color:var(--green)}}h1{{font-size:36px;line-height:1.3;margin:14px 0 10px}}
.subtitle,.meta,footer{{color:var(--muted)}}.meta{{overflow-wrap:anywhere;font-size:13px}}.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:30px 0}}
.stat{{background:white;border:1px solid var(--line);border-radius:12px;padding:20px}}.stat strong{{display:block;font-size:32px;line-height:1.4}}
.stat span{{color:var(--muted);font-size:13px}}h2{{font-size:22px;margin-top:32px}}.note{{padding:15px 18px;background:#e7efe9;border-radius:8px}}
.alert{{background:white;border:1px solid var(--line);border-radius:12px;padding:23px;margin:16px 0;overflow-wrap:anywhere}}
.alert-heading{{display:flex;gap:12px;align-items:center;flex-wrap:wrap}}h3{{font-size:19px;margin:0}}.rule{{margin-left:auto;color:var(--muted);font:12px/1.5 monospace}}
.badge{{font-size:12px;padding:3px 10px;border-radius:6px;font-weight:700}}.high{{background:#fce1dc;color:#9a3029}}.medium{{background:#fff0ce;color:#805409}}
.source{{font-family:monospace;font-size:15px}}.source span{{color:var(--muted)}}.action{{border-left:3px solid #aacabb;padding-left:12px}}
summary{{cursor:pointer;color:var(--green);font-weight:600}}.table-wrap{{overflow-x:auto;margin-top:12px}}table{{width:100%;border-collapse:collapse;font-size:12px;text-align:left}}
th,td{{padding:10px;border-bottom:1px solid var(--line);vertical-align:top}}th{{white-space:nowrap;color:var(--muted)}}td:nth-child(2){{white-space:nowrap}}
.empty{{padding:30px;background:white;border-radius:12px}}footer{{border-top:1px solid var(--line);margin-top:32px;padding-top:16px;font-size:12px}}
@media(max-width:650px){{main{{padding:24px 14px}}h1{{font-size:28px}}.stats{{grid-template-columns:repeat(2,1fr)}}.rule{{margin-left:0;width:100%}}.alert{{padding:18px}}}}
@media print{{body{{background:white}}main{{padding:0}}details{{display:block}}.alert{{break-inside:avoid}}}}
</style></head><body><main>
<header><div class="brand">GUARDLOG / SECURITY LAB</div><h1>让日志成为可追溯的安全证据</h1>
<p class="subtitle">本地日志分析 · 四类规则 · 可展开证据 · 离线报告</p>
<p class="meta">分析 #{_e(report['run_id'])} · 输入 {_e(report['source_name'])}<br>
日志范围 {_e(summary['first_seen'])} → {_e(summary['last_seen'])}<br>
生成时间 {_e(report['generated_at'])} · 所有时间统一为 UTC</p></header>
<section class="stats" aria-label="分析统计">
<div class="stat"><strong>{summary['event_count']}</strong><span>日志事件 / {summary['source_ip_count']} 个来源 IP</span></div>
<div class="stat"><strong>{summary['alert_count']}</strong><span>聚合告警</span></div>
<div class="stat"><strong>{summary['high_count']}</strong><span>高优先级 / 待核实</span></div>
<div class="stat"><strong>{summary['medium_count']}</strong><span>中优先级 / 待排查</span></div></section>
<div class="note">告警表示规则命中，需要结合上下文调查。未触发规则不代表系统安全。
本项目是离线教学工具，检测结果不等同于已确认的攻击或入侵。</div>
<h2>告警与调查线索</h2>{alerts_html}
<footer>GuardLog v1.0 · Python 标准库实现 · 不加载外部资源<br>
输入 SHA-256：{_e(report['source_sha256'])}<br>
参数：{_e(json.dumps(report['settings'], ensure_ascii=False, sort_keys=True))}</footer>
</main></body></html>"""


def write_reports(directory: Path, report: dict) -> tuple[Path, Path]:
    directory.mkdir(parents=True, exist_ok=True)
    html_path = directory / "report.html"
    json_path = directory / "report.json"
    html_path.write_text(render_html(report), encoding="utf-8")
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return html_path, json_path
