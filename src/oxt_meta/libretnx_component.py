# -*- coding: utf-8 -*-
"""LibreTNX.oxt UNO component entry point."""

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_PYPATH = os.path.join(_HERE, "pythonpath")
if _PYPATH not in sys.path:
    sys.path.insert(0, _PYPATH)

from libretnx.main import LibreTNXDispatcher, g_ImplementationHelper  # noqa: E402, F401
