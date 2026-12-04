"""命令行入口：把解析、检测、数据库和报告模块串起来。"""

import argparse
import hashlib
import sqlite3
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .config import Settings
from .demo import write_demo
from .detectors import detect
from .parser import parse_lines
from .report import build_report, write_reports
from .storage import list_runs, save_run


def analyze(input_path: Path, output: Path, db_path: Path, settings: Settings) -> dict:
    # 不能覆盖输入或数据库；配置路径由命令行入口另外检查。
    source = input_path.resolve()
    database = db_path.resolve()
    targets = {output.resolve() / "report.html", output.resolve() / "report.json"}
    if source == database or source in targets or database in targets:
        raise ValueError("输入、数据库和报告文件必须使用不同路径")
    # 解析和哈希使用同一份快照，避免读取两次时文件被修改。
    raw = input_path.read_bytes()
    events = parse_lines(raw.decode("utf-8-sig").splitlines())
    alerts = detect(events, settings)
    metadata = {
        "version": __version__,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_name": input_path.name,
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "settings": asdict(settings),
    }
    metadata["run_id"] = save_run(db_path, metadata, events, alerts)
    report = build_report(metadata, events, alerts)
    html_path, json_path = write_reports(output, report)
    print(f"分析完成：{len(events)} 条事件，{len(alerts)} 条告警")
    print(f"高优先级：{report['summary']['high_count']}；中优先级：{report['summary']['medium_count']}")
    print(f"HTML 报告：{html_path.resolve()}")
    print(f"JSON 报告：{json_path.resolve()}")
    print(f"数据库：{db_path.resolve()}（分析编号 {metadata['run_id']}）")
    return report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="GuardLog：离线安全日志分析学习项目")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    demo = commands.add_parser("demo", help="生成模拟日志并完成一次分析")
    demo.add_argument("--output", type=Path, default=Path("artifacts/demo"), help="演示报告目录")
    analysis = commands.add_parser("analyze", help="分析符合项目格式的 JSONL 日志")
    analysis.add_argument("--input", type=Path, required=True, help="输入 JSONL 路径")
    analysis.add_argument("--output", type=Path, default=Path("artifacts/report"), help="报告目录")
    analysis.add_argument("--config", type=Path, help="JSON 规则配置；省略时使用内置默认值")
    for command in (demo, analysis):
        command.add_argument("--db", type=Path, default=Path("artifacts/guardlog.db"), help="SQLite 路径")
    history = commands.add_parser("history", help="查看最近 10 次分析")
    history.add_argument("--db", type=Path, default=Path("artifacts/guardlog.db"))
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "demo":
            sample = args.output / "sample.jsonl"
            if sample.resolve() == args.db.resolve():
                raise ValueError("数据库路径不能与演示日志相同")
            write_demo(sample)
            analyze(sample, args.output, args.db, Settings())
        elif args.command == "analyze":
            if args.config is not None:
                protected = args.config.resolve()
                destinations = {args.db.resolve(), args.output.resolve() / "report.html",
                                args.output.resolve() / "report.json"}
                if protected in destinations:
                    raise ValueError("输出路径不能覆盖配置文件")
            analyze(args.input, args.output, args.db, Settings.load(args.config))
        elif args.command == "history":
            rows = list_runs(args.db)
            if not rows:
                print("暂无分析记录")
            for row in rows:
                print(f"#{row['id']} | {row['created_at']} | {row['source_name']} | "
                      f"{row['event_count']} 条事件 | {row['alert_count']} 条告警")
    except (OSError, ValueError, TypeError, sqlite3.Error) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    return 0
