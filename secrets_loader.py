from __future__ import annotations

import os
from pathlib import Path


_SECRETS_CACHE: dict[Path, dict[str, str]] = {}


def _parse_secrets_file(secrets_path: Path) -> dict[str, str]:
    # Nacita secrets.txt vo formate KEY=VALUE, ignoruje prazdne riadky a komentare.
    secrets: dict[str, str] = {}
    if not secrets_path.exists():
        return secrets

    for raw_line in secrets_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            secrets[key] = value

    return secrets


def load_secrets(root_dir: Path) -> dict[str, str]:
    # Cache je viazana na absolutnu cestu k suboru, aby sa subor necital opakovane.
    secrets_path = (root_dir / "secrets.txt").resolve()
    if secrets_path not in _SECRETS_CACHE:
        _SECRETS_CACHE[secrets_path] = _parse_secrets_file(secrets_path)
    return _SECRETS_CACHE[secrets_path]


def get_secret(root_dir: Path, key: str, default: str = "") -> str:
    # Priorita: premenna prostredia > secrets.txt > default.
    env_value = os.getenv(key)
    if env_value:
        return env_value

    return load_secrets(root_dir).get(key, default)

