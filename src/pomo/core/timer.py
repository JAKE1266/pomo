"""进度渲染原语(纯函数):mm:ss 格式化与单行进度条。

排版借助同系列微库 cjktable(https://github.com/JAKE1266/cjktable),
保证 CJK 标签与进度条对齐。
"""

from __future__ import annotations

from pomo._vendor.cjktable import pad, truncate

_LABEL_WIDTH = 14


def format_mmss(seconds: float) -> str:
    """秒数 → ``MM:SS``(分钟数不封顶,一小时显示 ``60:00``)。"""
    seconds = max(0, int(seconds))
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def progress_line(elapsed: float, total: float, label: str = "",
                  width: int = 28) -> str:
    """渲染一行进度:``标签 ██████░░░░ 12:03 / 25:00``。

    ``elapsed`` 超出 ``total`` 时按满进度显示;``label`` 超宽自动截断。
    """
    if total <= 0:
        raise ValueError(f"total 必须大于 0:{total}")
    elapsed = max(0.0, min(float(elapsed), float(total)))
    filled = round(elapsed / total * width)
    bar = "█" * filled + "░" * (width - filled)
    name = pad(truncate(label, 12), _LABEL_WIDTH)
    return f"{name} {bar} {format_mmss(elapsed)} / {format_mmss(total)}"
