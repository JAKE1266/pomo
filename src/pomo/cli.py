"""pomo 命令行入口。

::

    pomo start 25 --label 写作       # 25 分钟专注
    pomo start 5 --break             # 5 分钟休息
    pomo start 25 --instant          # 跳过倒计时直接记录(测试/演示)
    pomo stats                       # 今日与累计统计
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from datetime import datetime

from . import __version__
from .core.sessions import DEFAULT_PATH, SessionStore
from .core.timer import format_mmss, progress_line

_POLL_INTERVAL = 0.25


def _configure_standard_streams() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="replace")


def _run_timer(minutes: float, label: str, kind: str, store: SessionStore) -> int:
    """阻塞式倒计时;Ctrl+C 中断时按实际时长记录。"""
    total = max(1, round(minutes * 60))
    started = datetime.now().replace(microsecond=0)
    kind_label = "休息" if kind == "break" else "专注"
    start_wall = time.monotonic()
    elapsed = 0.0
    print(f"{kind_label}:{label or '(无标签)'} · {format_mmss(total)}"
          f" · Ctrl+C 中断并记录")
    try:
        while True:
            elapsed = time.monotonic() - start_wall
            if elapsed >= total:
                elapsed = total
                break
            print("\r" + progress_line(elapsed, total, label, width=28),
                  end="", flush=True)
            time.sleep(min(_POLL_INTERVAL, total - elapsed))
    except KeyboardInterrupt:
        pass  # 中断:按实际经过时长记录

    minutes_actual = round(elapsed / 60, 2)
    record = store.add(start=started, minutes=max(0.1, minutes_actual),
                       kind=kind, label=label)
    finished = "完成" if elapsed >= total else f"中断于 {format_mmss(elapsed)}"
    print(f"\r{progress_line(elapsed, total, label, width=28)}")
    print(f"\a[{kind_label}结束] {label or '(无标签)'} · "
          f"{record['minutes']} 分钟({finished})")
    return 0


def cmd_start(args) -> int:
    store = SessionStore(args.store)
    kind = "break" if args.break_ else "focus"
    if args.instant:
        record = store.add(start=datetime.now().replace(microsecond=0),
                           minutes=args.minutes, kind=kind, label=args.label)
        print(f"[OK] 已直接记录:{kind} {record['minutes']} 分钟 · {args.label}")
        return 0
    return _run_timer(args.minutes, args.label, kind, store)


def cmd_stats(args) -> int:
    store = SessionStore(args.store)
    stats = store.stats()
    if args.json:
        print(json.dumps(stats, ensure_ascii=False, indent=2))
        return 0

    print(f"今日({stats['day']}):{stats['today']['count']} 次 · "
          f"{stats['today']['minutes']} 分钟")
    print(f"累计:{stats['total']['count']} 次 · {stats['total']['minutes']} 分钟")
    by_label = stats["total"]["by_label"]
    if by_label:
        print("\n按标签(累计):")
        for label, summary in by_label.items():
            print(f"  {label}  {summary['count']} 次 · {summary['minutes']} 分钟")
    if stats["today"]["count"] == 0:
        print("\n今天还没有记录,来一发:pomo start 25 --label 写作")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pomo",
        description="pomo —— 零依赖的番茄钟:终端倒计时 + 会话记录 + 统计",
    )
    parser.add_argument("--version", action="version", version=f"pomo {__version__}")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("start", help="开始一个番茄钟")
    p.add_argument("minutes", type=str, nargs="?", default="25.0",
                   help="时长分钟数(默认 25;--break 时默认 5)")
    p.add_argument("-l", "--label", default="", help="标签,如 写作 / 复习")
    p.add_argument("-b", "--break", dest="break_", action="store_true",
                   help="休息模式(默认时长 5 分钟)")
    p.add_argument("--instant", action="store_true",
                   help="跳过倒计时直接记录整段时长(测试/补录用)")
    p.add_argument("--store", default=None, help=f"会话文件路径(默认 {DEFAULT_PATH})")
    p.set_defaults(func=cmd_start)

    p = sub.add_parser("stats", help="今日与累计统计")
    p.add_argument("--store", default=None, help=f"会话文件路径(默认 {DEFAULT_PATH})")
    p.add_argument("--json", action="store_true", help="以 JSON 输出")
    p.set_defaults(func=cmd_stats)

    return parser


def main(argv=None) -> int:
    _configure_standard_streams()
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    if getattr(args, "minutes", None) is not None:
        try:
            value = float(args.minutes)
        except ValueError:
            print(f"错误:分钟数必须是数字:{args.minutes!r}", file=sys.stderr)
            return 1
        if getattr(args, "break_", False) and value == 25.0:
            value = 5.0  # 休息模式默认 5 分钟
        if not math.isfinite(value) or value <= 0 or value > 24 * 60:
            print(f"错误:分钟数应在 (0, 1440] 内:{value}", file=sys.stderr)
            return 1
        args.minutes = value
    try:
        return args.func(args)
    except KeyboardInterrupt:
        print("\n已取消。")
        return 130
    except BrokenPipeError:
        return 0
    except (ValueError, TypeError, OSError) as exc:
        print(f"错误:{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
