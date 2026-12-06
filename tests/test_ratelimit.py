"""Tests for the proxy-aware rate-limit key function (ratelimit.get_client_ip)."""

import os
from types import SimpleNamespace

os.environ.setdefault("TRUSTED_PROXY_CIDRS", "172.18.0.0/16")

from ratelimit import get_client_ip

PROXY_IP = "172.18.0.2"
CLIENT_IP = "203.0.113.9"


def make_request(peer, xff=None):
    headers = {}
    if xff is not None:
        headers["x-forwarded-for"] = xff
    return SimpleNamespace(client=SimpleNamespace(host=peer), headers=headers)


def test_direct_client_keys_on_its_own_ip():
    assert get_client_ip(make_request(CLIENT_IP)) == CLIENT_IP


def test_untrusted_peer_cannot_spoof_x_forwarded_for():
    request = make_request(CLIENT_IP, xff="1.1.1.1")
    assert get_client_ip(request) == CLIENT_IP


def test_trusted_proxy_passes_through_the_client_ip():
    request = make_request(PROXY_IP, xff=CLIENT_IP)
    assert get_client_ip(request) == CLIENT_IP


def test_last_x_forwarded_for_entry_wins_behind_trusted_proxy():
    # A caller can prepend a fake X-Forwarded-For; the proxy then appends the
    # address it actually observed, so the last entry is the trustworthy one.
    request = make_request(PROXY_IP, xff=f"1.1.1.1, {CLIENT_IP}")
    assert get_client_ip(request) == CLIENT_IP


def test_trusted_proxy_without_header_falls_back_to_peer():
    assert get_client_ip(make_request(PROXY_IP)) == PROXY_IP
