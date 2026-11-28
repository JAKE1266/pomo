"""会话 JSON 记录与统计(跨进程锁 + 唯一临时文件 + 原子替换)。"""

from __future__ import annotations

from contextlib import contextmanager
from datetime import date, datetime
import json
import math
import os
from pathlib import Path
import tempfile
import time

if os.name == "nt":
    import msvcrt
else:
    import fcntl

DEFAULT_PATH = Path.home() / ".pomo" / "sessions.json"

_KINDS = ("focus", "break")


def _atomic_write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            prefix=f".{path.name}.", suffix=".json.tmp", delete=False,
        ) as tmp_file:
            tmp_path = Path(tmp_file.name)
            json.dump(payload, tmp_file, ensure_ascii=False, indent=2)
            tmp_file.write("\n")
            tmp_file.flush()
            os.fsync(tmp_file.fileno())
        os.replace(tmp_path, path)
        tmp_path = None
        if os.name != "nt":
            dir_fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)


class SessionStore:
    """一个 JSON 文件对应的会话存储。"""

    def __init__(self, path=None):
        self.path = Path(path) if path else DEFAULT_PATH
        self.data = {"sessions": []}
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            self.data = {"sessions": []}
            return
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"会话文件损坏,不是合法 JSON:{self.path}({exc})") from exc
        sessions = []
        for item in raw.get("sessions", []):
            sessions.append({
                "start": str(item["start"]),
                "minutes": float(item["minutes"]),
                "kind": str(item["kind"]),
                "label": str(item.get("label", "")),
            })
        self.data = {"sessions": sessions}

    @contextmanager
    def _locked(self, *, reload: bool = False):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.path.with_name(self.path.name + ".lock")
        with lock_path.open("a+b") as lock_file:
            lock_file.seek(0, os.SEEK_END)
            if lock_file.tell() == 0:
                lock_file.write(b"\0")
                lock_file.flush()
            lock_file.seek(0)
            if os.name == "nt":
                while True:
                    try:
                        msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
                        break
                    except OSError:
                        time.sleep(0.01)
            else:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
            try:
                if reload:
                    self._load()
                yield
            finally:
                lock_file.seek(0)
                if os.name == "nt":
                    msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)

    def _write(self) -> None:
        _atomic_write(self.path, self.data)

    def save(self) -> None:
        with self._locked():
            self._write()

    def add(self, start: datetime, minutes: float, kind: str = "focus",
            label: str = "") -> dict:
        """记录一次会话并落盘。``minutes`` 保留两位小数。"""
        if kind not in _KINDS:
            raise ValueError(f"会话类型只能是 focus/break:{kind!r}")
        if (not isinstance(minutes, (int, float)) or not math.isfinite(minutes)
                or minutes <= 0):
            raise ValueError(f"分钟数必须为正数:{minutes!r}")
        with self._locked(reload=True):
            record = {
                "start": start.replace(microsecond=0).isoformat(sep=" "),
                "minutes": round(float(minutes), 2),
                "kind": kind,
                "label": label.strip(),
            }
            self.data["sessions"].append(record)
            self._write()
        return record

    def records(self, day: date | None = None, kind: str | None = None) -> list:
        """按日期 / 类型过滤会话(按开始时间升序)。"""
        result = []
        for record in self.data["sessions"]:
            if day is not None and not record["start"].startswith(day.isoformat()):
                continue
            if kind is not None and record["kind"] != kind:
                continue
            result.append(record)
        return sorted(result, key=lambda r: r["start"])

    def stats(self, day: date | None = None) -> dict:
        """统计:当日(可注入日期)与累计的次数 / 分钟数,以及按标签汇总。"""
        all_records = self.records()
        today_records = self.records(day=day or date.today())

        def summarize(records: list) -> dict:
            by_label: dict = {}
            for record in records:
                key = record["label"] or "(无标签)"
                count, minutes = by_label.get(key, (0, 0.0))
                by_label[key] = (count + 1, minutes + record["minutes"])
            ordered = {label: {"count": c, "minutes": round(m, 2)}
                       for label, (c, m) in sorted(by_label.items(),
                                                   key=lambda kv: -kv[1][1])}
            return {
                "count": len(records),
                "minutes": round(sum(r["minutes"] for r in records), 2),
                "by_label": ordered,
            }

        return {
            "day": (day or date.today()).isoformat(),
            "today": summarize(today_records),
            "total": summarize(all_records),
        }
