"""验证规则边界、数据隔离和完整分析流程，运行时不需要网络。"""

import io
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing, redirect_stderr, redirect_stdout
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from guardlog.cli import main
from guardlog.config import Settings
from guardlog.demo import build_demo, write_demo
from guardlog.detectors import detect, sensitive_reason
from guardlog.models import Event
from guardlog.parser import LogFormatError, load_events, parse_event
from guardlog.report import build_report, render_html
from guardlog.storage import list_runs, save_run


BASE = datetime(2026, 1, 15, tzinfo=timezone.utc)


def auth(index, second, outcome="failure", user="alice", ip="192.0.2.1"):
    return Event(index, BASE + timedelta(seconds=second), "auth", ip,
                 user=user, outcome=outcome)


def http(index, second, path, ip="192.0.2.2"):
    return Event(index, BASE + timedelta(seconds=second), "http", ip,
                 method="GET", path=path, status=404)


def metadata():
    return {"generated_at": BASE.isoformat(), "source_name": "sample.jsonl",
            "source_sha256": "a" * 64, "settings": asdict(Settings()), "run_id": 1}


class DetectionTests(unittest.TestCase):
    def test_threshold_and_no_duplicate_during_burst(self):
        self.assertEqual([], detect([auth(i, i) for i in range(4)], Settings()))
        alerts = detect([auth(i, i) for i in range(12)], Settings())
        self.assertEqual(["AUTH_FAILURE_BURST"], [alert.rule_id for alert in alerts])
        self.assertEqual((0, 1, 2, 3, 4), alerts[0].evidence_ids)

    def test_failure_window_includes_boundary(self):
        events = [auth(i, second) for i, second in enumerate([0, 100, 200, 250, 300])]
        self.assertEqual(1, len(detect(events, Settings())))
        events[-1] = auth(4, 301)
        self.assertEqual([], detect(events, Settings()))

    def test_identity_is_ip_and_account(self):
        events = [auth(i, i, user=f"user{i % 2}") for i in range(8)]
        self.assertEqual([], detect(events, Settings()))
        events = [auth(i, i, ip=f"192.0.2.{i}") for i in range(8)]
        self.assertEqual([], detect(events, Settings()))

    def test_success_correlates_only_same_identity(self):
        failures = [auth(i, i) for i in range(5)]
        other = auth(5, 10, "success", user="bob")
        self.assertNotIn("AUTH_SUCCESS_AFTER_FAILURES",
                         [alert.rule_id for alert in detect(failures + [other], Settings())])
        alerts = detect(failures + [auth(5, 10, "success")], Settings())
        correlated = [alert for alert in alerts if alert.severity == "high"]
        self.assertEqual((0, 1, 2, 3, 4, 5), correlated[0].evidence_ids)

    def test_success_window_and_reset(self):
        failures = [auth(i, i * 10) for i in range(5)]
        within = detect(failures + [auth(5, 600, "success")], Settings())
        outside = detect(failures + [auth(5, 601, "success")], Settings())
        self.assertEqual(1, sum(alert.severity == "high" for alert in within))
        self.assertEqual(0, sum(alert.severity == "high" for alert in outside))
        after_reset = failures + [auth(5, 50, "success"), auth(6, 55, "success")]
        self.assertEqual(1, sum(alert.severity == "high" for alert in detect(after_reset, Settings())))

    def test_separate_bursts_can_alert_again(self):
        events = [auth(i, i) for i in range(5)] + [auth(10 + i, 700 + i) for i in range(5)]
        self.assertEqual(2, len(detect(events, Settings())))

    def test_scan_distinct_paths_and_time_window(self):
        settings = Settings(scan_threshold=3, scan_window_seconds=60)
        events = [http(1, 0, "/a"), http(2, 30, "/b"), http(3, 60, "/c")]
        self.assertEqual(1, len(detect(events, settings)))
        events[-1] = http(3, 61, "/c")
        self.assertEqual([], detect(events, settings))
        repeated = [http(i, i, f"/search?q={i}") for i in range(15)]
        self.assertEqual([], detect(repeated, settings))

    def test_path_matching_decoding_and_false_positive(self):
        for path in ["/.env", "/.env.production", "/.git/config", "/%252e%252e/etc/passwd",
                     "/..%5cwindows/win.ini", "/etc/passwd?download=1"]:
            with self.subTest(path=path):
                self.assertIsNotNone(sensitive_reason(path))
        for path in ["/environment", "/.environment", "/docs/git", "/file..txt", "//[bad"]:
            self.assertIsNone(sensitive_reason(path))

    def test_normal_traffic_has_no_alerts(self):
        events = [auth(1, 0, "success"), auth(2, 5), auth(3, 10, "success"), http(4, 15, "/")]
        self.assertEqual([], detect(events, Settings()))

    def test_demo_expected_results_and_unsorted_input(self):
        events = [parse_event(row, index) for index, row in enumerate(build_demo(), start=1)]
        alerts = detect(list(reversed(events)), Settings())
        self.assertEqual(36, len(events))
        self.assertEqual(5, len(alerts))
        self.assertEqual(1, sum(alert.severity == "high" for alert in alerts))
        self.assertEqual(alerts, detect(events, Settings()))


class ParserAndConfigTests(unittest.TestCase):
    def test_timezone_normalization(self):
        event = parse_event({"timestamp": "2026-01-15T08:00:00+08:00", "kind": "auth",
                             "src_ip": "2001:db8::1", "user": "a", "outcome": "failure"}, 8)
        self.assertEqual(BASE, event.timestamp)
        self.assertEqual(8, event.id)

    def test_bad_fields_are_rejected(self):
        valid = build_demo()[0]
        for change in [{"src_ip": "not-an-ip"}, {"kind": "unknown"},
                       {"timestamp": "2026-01-15T00:00:00"}, {"outcome": "unknown"}, {"user": ""}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                parse_event({**valid, **change}, 1)
        with self.assertRaises(ValueError):
            parse_event({"timestamp": BASE.isoformat(), "kind": "http", "src_ip": "192.0.2.1",
                         "method": "GET", "path": "/", "status": True}, 1)

    def test_error_line_numbers_and_bom(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "log.jsonl"
            path.write_text(json.dumps(build_demo()[0]) + "\n\ninvalid\n", encoding="utf-8-sig")
            with self.assertRaisesRegex(LogFormatError, "第 3 行"):
                load_events(path)
            path.write_text("\n", encoding="utf-8")
            with self.assertRaisesRegex(LogFormatError, "没有有效事件"):
                load_events(path)

    def test_config_rejects_typos_and_invalid_types(self):
        for settings in [{"failure_threshold": True}, {"failure_threshold": 0},
                         {"scan_threshold": 1}, {"success_window_seconds": 100}]:
            with self.subTest(settings=settings), self.assertRaises(ValueError):
                Settings(**settings)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text('{"failure_threshhold": 5}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "未知配置"):
                Settings.load(path)


class IntegrationTests(unittest.TestCase):
    def test_cli_reports_and_database(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output, database = root / "reports", root / "audit.db"
            with redirect_stdout(io.StringIO()):
                result = main(["demo", "--output", str(output), "--db", str(database)])
            self.assertEqual(0, result)
            report = json.loads((output / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(36, report["summary"]["event_count"])
            self.assertEqual(5, report["summary"]["alert_count"])
            self.assertIn("连续失败后登录成功", (output / "report.html").read_text(encoding="utf-8"))
            self.assertEqual(1, len(list_runs(database)))
            with closing(sqlite3.connect(database)) as connection:
                self.assertEqual(36, connection.execute("SELECT COUNT(*) FROM events").fetchone()[0])
                self.assertEqual(5, connection.execute("SELECT COUNT(*) FROM alerts").fetchone()[0])
            with redirect_stdout(io.StringIO()):
                self.assertEqual(0, main(["history", "--db", str(database)]))

    def test_report_escapes_untrusted_log_fields(self):
        username = '<script>alert("x")</script>'
        events = [auth(i, i, user=username) for i in range(5)]
        html = render_html(build_report(metadata(), events, detect(events, Settings())))
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("Content-Security-Policy", html)

    def test_sql_values_are_parameterized(self):
        username = "alice'); DROP TABLE runs;--"
        events = [auth(i, i, user=username) for i in range(5)]
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "audit.db"
            save_run(database, metadata(), events, detect(events, Settings()))
            self.assertEqual(1, len(list_runs(database)))
            with closing(sqlite3.connect(database)) as connection:
                value = connection.execute("SELECT data_json FROM events LIMIT 1").fetchone()[0]
                self.assertEqual(username, json.loads(value)["user"])

    def test_database_transaction_rolls_back_incomplete_run(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "audit.db"
            with self.assertRaises(sqlite3.IntegrityError):
                save_run(database, metadata(), [auth(1, 0), auth(1, 1)], [])
            self.assertEqual([], list_runs(database))

    def test_invalid_input_does_not_create_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "bad.jsonl"
            source.write_text("not json", encoding="utf-8")
            with redirect_stderr(io.StringIO()):
                result = main(["analyze", "--input", str(source), "--output", str(root / "out"),
                               "--db", str(root / "audit.db")])
            self.assertEqual(2, result)
            self.assertFalse((root / "out").exists())
            self.assertFalse((root / "audit.db").exists())

    def test_output_cannot_overwrite_input_or_config(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "report.json"
            write_demo(source)
            original = source.read_bytes()
            with redirect_stderr(io.StringIO()):
                result = main(["analyze", "--input", str(source), "--output", str(root)])
            self.assertEqual(2, result)
            self.assertEqual(original, source.read_bytes())
            config = root / "report.html"
            config.write_text("{}", encoding="utf-8")
            with redirect_stderr(io.StringIO()):
                result = main(["analyze", "--input", str(source), "--config", str(config),
                               "--output", str(root)])
            self.assertEqual(2, result)
            self.assertEqual("{}", config.read_text(encoding="utf-8"))

    def test_history_does_not_create_database(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "missing.db"
            with redirect_stderr(io.StringIO()):
                self.assertEqual(2, main(["history", "--db", str(database)]))
            self.assertFalse(database.exists())


if __name__ == "__main__":
    unittest.main()
