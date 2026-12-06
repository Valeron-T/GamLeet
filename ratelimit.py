"""Shared SlowAPI rate limiter instance.

Imported by main.py (which registers it on the app) and by the routers that
apply per-endpoint limits.
"""

import ipaddress
import logging
import os

from fastapi import Request
from slowapi import Limiter

logger = logging.getLogger(__name__)

# CIDRs whose X-Forwarded-For header may be trusted: the reverse proxy
# (Traefik on the sure_sure_net Docker network in docker-compose.yml).
# Set TRUSTED_PROXY_CIDRS to the proxy's real subnet, e.g. "172.18.0.0/16".
# The header is ignored for any other peer, so a direct client cannot spoof
# its IP to dodge the rate limits.
_DEFAULT_TRUSTED = "172.16.0.0/12"


def _load_trusted_proxies():
    networks = []
    for part in os.getenv("TRUSTED_PROXY_CIDRS", _DEFAULT_TRUSTED).split(","):
        part = part.strip()
        if not part:
            continue
        try:
            networks.append(ipaddress.ip_network(part))
        except ValueError:
            logger.warning("Ignoring invalid TRUSTED_PROXY_CIDRS entry: %r", part)
    return networks


TRUSTED_PROXIES = _load_trusted_proxies()


def get_client_ip(request: Request) -> str:
    """Rate-limit key: the real client IP, proxy-aware.

    The API sits behind Traefik, so request.client.host is normally the
    proxy's address, not the caller's. Only when the direct peer is a trusted
    proxy do we read X-Forwarded-For, and we take its LAST entry: that is the
    address the trusted proxy itself observed. Earlier entries come from the
    caller and can be spoofed.
    """
    peer = request.client.host if request.client else ""
    try:
        peer_ip = ipaddress.ip_address(peer)
    except ValueError:
        return peer or "unknown"
    if any(peer_ip in net for net in TRUSTED_PROXIES):
        xff = request.headers.get("x-forwarded-for")
        if xff:
            return xff.split(",")[-1].strip()
    return peer


limiter = Limiter(key_func=get_client_ip)
