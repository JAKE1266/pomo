"""计时渲染、会话存储与 CLI 端到端测试。"""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from pomo.cli import main
from pomo.core.timer import format_mmss, progress_line
from pomo.core.sessions import SessionStore
from pomo._vendor.cjktable import width


class FormatTest(unittest.TestCase):
    def test_mmss(self):
        self.assertEqual(format_mmss(0), "00:00")
        self.assertEqual(format_mmss(61), "01:01")
        self.assertEqual(format_mmss(3600), "60:00")
        self.assertEqual(format_mmss(-5), "00:00")  # 负数夹为 0


class ProgressLineTest(unittest.TestCase):
    def test_zero_elapsed(self):
        line = progress_line(0, 1500, "写作", width=10)
        self.assertIn("░" * 10, line)
        self.assertIn("00:00 / 25:00", line)

    def test_half(self):
        line = progress_line(750, 1500, "写作", width=10)
        self.assertIn("█" * 5, line)

    def test_full_and_overflow_clamped(self):
        for elapsed in (1500, 9999):
            line = progress_line(elapsed, 1500, "x", width=10)
            self.assertIn("█" * 10, line)
        self.assertIn("25:00 / 25:00", progress_line(9999, 1500, "x", width=10))

    def test_cjk_label_aligned_and_truncated(self):
        # 不变式:无论标签多长,进度条都从同一显示列开始(标签列宽 14 + 1 个分隔空格)
        long_line = progress_line(10, 100, "一个特别特别长的标签", width=10)
        self.assertIn("…", long_line)                              # 超宽截断
        self.assertEqual(width(long_line.split("█")[0]), 15)
        short_line = progress_line(10, 100, "中文", width=10)
        self.assertEqual(width(short_line.split("█")[0]), 15)

    def test_total_validation(self):
        with self.assertRaises(ValueError):
            progress_line(1, 0, "x")


class SessionStoreTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "sessions.json"
        self.store = SessionStore(self.path)
        self.morning = datetime(2026, 11, 21, 9, 0, 0)
        self.evening = datetime(2026, 11, 21, 21, 30, 0)
        self.yesterday = datetime(2026, 11, 20, 10, 0, 0)

    def test_add_and_persist(self):
        self.store.add(self.morning, 25, "focus", "写作")
        again = SessionStore(self.path)
        self.assertEqual(len(again.records()), 1)
        record = again.records()[0]
        self.assertEqual(record["start"], "2026-11-21 09:00:00")
        self.assertEqual(record["minutes"], 25.0)

    def test_add_reloads_stale_snapshot(self):
        self.store.add(self.morning, 25, label="first")
        stale = SessionStore(self.path)
        self.store.add(self.evening, 5, "break", "second")
        stale.add(self.yesterday, 30, label="third")
        self.assertEqual(len(SessionStore(self.path).records()), 3)

    def test_concurrent_adds_preserve_all_records(self):
        gate = self.path.parent / "gate"
        child = """
import sys
import time
from datetime import datetime
from pathlib import Path
from pomo.core.sessions import SessionStore

store = SessionStore(Path(sys.argv[1]))
print("ready", flush=True)
while not Path(sys.argv[2]).exists():
    time.sleep(0.005)
store.add(datetime(2026, 11, 28, 9, 0), 25, label=sys.argv[3])
"""
        procs = [subprocess.Popen(
            [sys.executable, "-c", child, str(self.path), str(gate), str(i)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        ) for i in range(8)]
        try:
            for proc in procs:
                self.assertEqual(proc.stdout.readline().strip(), "ready")
        finally:
            gate.touch()
        for proc in procs:
            _, err = proc.communicate(timeout=30)
            self.assertEqual(proc.returncode, 0, err)
        records = SessionStore(self.path).records()
        self.assertEqual(len(records), 8)
        self.assertEqual(sorted(r["label"] for r in records),
                         sorted(str(i) for i in range(8)))
        self.assertFalse(any(p.name.endswith(".tmp")
                             for p in self.path.parent.iterdir()))

    def test_filters(self):
        self.store.add(self.morning, 25, "focus", "写作")
        self.store.add(self.evening, 5, "break", "散步")
        self.store.add(self.yesterday, 30, "focus", "复习")
        self.assertEqual(len(self.store.records(day=datetime(2026, 11, 21).date())), 2)
        self.assertEqual(len(self.store.records(kind="focus")), 2)
        self.assertEqual(len(self.store.records(kind="break")), 1)

    def test_stats_by_label(self):
        self.store.add(self.morning, 25, "focus", "写作")
        self.store.add(self.evening, 25, "focus", "写作")
        self.store.add(self.yesterday, 30, "focus", "复习")
        stats = self.store.stats(day=datetime(2026, 11, 21).date())
        self.assertEqual(stats["today"]["count"], 2)
        self.assertEqual(stats["today"]["minutes"], 50.0)
        self.assertEqual(stats["total"]["count"], 3)
        self.assertEqual(stats["total"]["by_label"]["写作"], {"count": 2, "minutes": 50.0})
        self.assertEqual(stats["total"]["by_label"]["复习"]["count"], 1)

    def test_validation(self):
        with self.assertRaises(ValueError):
            self.store.add(self.morning, 25, "nap")
        with self.assertRaises(ValueError):
            self.store.add(self.morning, -1)
        with self.assertRaises(ValueError):
            self.store.add(self.morning, 0)
        for bad in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                self.store.add(self.morning, bad)

    def test_corrupt_file(self):
        self.path.write_text("{broken", encoding="utf-8")
        with self.assertRaises(ValueError):
            SessionStore(self.path)


class CliTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store_path = str(Path(tmp.name) / "sessions.json")

    def run_cli(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = main(list(args))
        return code, stdout.getvalue(), stderr.getvalue()

    def test_instant_start_and_stats(self):
        code, out, _ = self.run_cli("start", "25", "--label", "写作",
                                    "--instant", "--store", self.store_path)
        self.assertEqual(code, 0, out)
        self.assertIn("已直接记录", out)
        code, out, _ = self.run_cli("stats", "--store", self.store_path)
        self.assertEqual(code, 0)
        self.assertIn("1 次", out)
        self.assertIn("25.0 分钟", out)
        self.assertIn("写作", out)

    def test_stats_json(self):
        self.run_cli("start", "5", "--break", "--instant", "--store", self.store_path)
        code, out, _ = self.run_cli("stats", "--store", self.store_path, "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["total"]["count"], 1)
        self.assertEqual(data["total"]["minutes"], 5.0)

    def test_break_default_minutes(self):
        code, out, _ = self.run_cli("start", "--break", "--instant",
                                    "--store", self.store_path)
        self.assertEqual(code, 0)
        data = json.loads(self.run_cli("stats", "--store", self.store_path,
                                       "--json")[1])
        self.assertEqual(data["total"]["minutes"], 5.0)

    def test_invalid_minutes(self):
        for bad in ("abc", "0", "-5", "2000", "nan", "inf"):
            code, _, err = self.run_cli("start", bad, "--instant",
                                        "--store", self.store_path)
            self.assertEqual(code, 1, bad)
            self.assertIn("分钟数", err)

    def test_empty_stats_hint(self):
        code, out, _ = self.run_cli("stats", "--store", self.store_path)
        self.assertEqual(code, 0)
        self.assertIn("今天还没有记录", out)

    def test_no_args_shows_help(self):
        code, out, _ = self.run_cli()
        self.assertEqual(code, 0)
        self.assertIn("usage", out.lower())

    def test_help_under_cp1252_uses_utf8(self):
        env = {**os.environ, "PYTHONIOENCODING": "cp1252:strict",
               "PYTHONUTF8": "0"}
        result = subprocess.run([sys.executable, "-m", "pomo", "--help"],
                                capture_output=True, env=env)
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode("utf-8"))
        self.assertIn("番茄钟", result.stdout.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
