"""pomo —— 零依赖的番茄钟命令行工具(倒计时 + 会话记录 + 统计)。

::

    from pomo import progress_line, SessionStore

    print(progress_line(600, 1500, "写作"))
"""

from pomo.core.sessions import SessionStore
from pomo.core.timer import progress_line

__version__ = "1.0.1"

__all__ = ["SessionStore", "progress_line", "__version__"]
