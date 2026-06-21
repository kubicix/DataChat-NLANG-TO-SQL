"""Resolve the Ollama base URL.

Preference order:
1. settings.OLLAMA_BASE_URL if set (e.g. http://localhost:11434 when backend runs on Windows).
2. WSL fallback: the Windows host is reachable via the default gateway in /etc/resolv.conf.
"""

import re
from pathlib import Path

from src.config.settings import settings

_DEFAULT_PORT = 11434


def _wsl_gateway_ip() -> str | None:
    try:
        content = Path("/etc/resolv.conf").read_text()
    except OSError:
        return None
    match = re.search(r"^nameserver\s+([\d.]+)", content, re.MULTILINE)
    return match.group(1) if match else None


def resolve_ollama_base_url() -> str:
    if settings.OLLAMA_BASE_URL:
        return settings.OLLAMA_BASE_URL.rstrip("/")
    gateway = _wsl_gateway_ip()
    host = gateway or "localhost"
    return f"http://{host}:{_DEFAULT_PORT}"
