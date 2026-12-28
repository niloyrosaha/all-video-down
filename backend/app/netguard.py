"""Refuse connections to anything that is not on the public internet.

A platform's answer names the addresses to download from. If one ever pointed
inside our own network, this stops it. It runs in every download process.
"""
import ipaddress
import socket

_real_getaddrinfo = socket.getaddrinfo


def is_public(address: str) -> bool:
    try:
        ip = ipaddress.ip_address(address.split("%")[0])
    except ValueError:
        return False
    mapped = getattr(ip, "ipv4_mapped", None)
    ip = mapped or ip
    return ip.is_global and not ip.is_multicast


def _guarded(host, *args, **kwargs):
    answers = _real_getaddrinfo(host, *args, **kwargs)
    public = [answer for answer in answers if is_public(answer[4][0])]
    if not public:
        raise OSError("address is not public")
    return public


def install() -> None:
    socket.getaddrinfo = _guarded
