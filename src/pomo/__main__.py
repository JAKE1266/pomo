"""支持 ``python -m pomo`` 直接运行。"""

import sys

from pomo.cli import main

if __name__ == "__main__":
    sys.exit(main())
