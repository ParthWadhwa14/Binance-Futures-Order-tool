"""Bot package.

Keep imports lightweight here to avoid side-effects at import time.
(Important for Streamlit, which imports modules at app startup.)
"""

from .client import get_client, get_mark_price
from .logger import setup_logger
from .validators import validate_order

__all__ = [
    "get_client",
    "get_mark_price",
    "setup_logger",
    "validate_order",
]
