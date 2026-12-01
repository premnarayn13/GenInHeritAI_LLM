"""SSRF protection for outbound narrator and webhook requests (Part 15.3)."""

from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urlparse

from app.core.errors import ErrorCode, ValidationError


def _is_forbidden_ip(ip_str: str) -> bool:
    try:
        addr = ipaddress.ip_address(ip_str)
    except ValueError:
        return True
    return (
        addr.is_private
        or addr.is_loopback
        or addr.is_link_local
        or addr.is_multicast
        or addr.is_reserved
        or addr.is_unspecified
    )


def validate_outbound_url(
    url: str,
    *,
    allowed_hosts: tuple[str, ...],
    resolve_dns: bool = False,
) -> str:
    """Validate URL for HTTPS, allow-listed hostname, and non-private target."""
    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise ValidationError("Outbound URL must use HTTPS", extra={"code": ErrorCode.E_POLICY.value})
    host = parsed.hostname
    if not host:
        raise ValidationError("Outbound URL missing hostname")
    host_lower = host.lower()
    if host_lower not in {h.lower() for h in allowed_hosts}:
        raise ValidationError(f"Host {host_lower!r} is not in allow-list")

    # Reject literal private/loopback IP addresses
    try:
        ipaddress.ip_address(host_lower)
        if _is_forbidden_ip(host_lower):
            raise ValidationError("Private or loopback target IP is forbidden")
    except ValueError:
        pass

    if resolve_dns:
        try:
            infos = socket.getaddrinfo(host_lower, parsed.port or 443, type=socket.SOCK_STREAM)
        except OSError as exc:
            raise ValidationError("DNS resolution failed for outbound host") from exc
        for info in infos:
            ip = str(info[4][0])
            if _is_forbidden_ip(ip):
                raise ValidationError("Resolved outbound address targets private/loopback space")

    return url
