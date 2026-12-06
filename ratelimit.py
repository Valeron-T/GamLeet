"""Shared SlowAPI rate limiter instance.

Imported by main.py (which registers it on the app) and by the routers that
apply per-endpoint limits.
"""

from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
