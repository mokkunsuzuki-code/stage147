# MIT License © 2025 Motohiro Suzuki
"""
Stage147-ready: Pluggable KeySource

Goal:
- Keep Stage146 compatibility (create_qkd_source / QKDKeySourceType)
- Add a generic pluggable KeySource architecture:
    - PRNG / OS entropy / File / (Stub) QKD etc.

Design:
- KeySource: minimal interface -> next_key(nbytes) -> bytes
- create_key_source(): unified factory
- create_qkd_source(): backward compatible alias

Notes:
- This file intentionally avoids external deps.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
import os
import secrets
from typing import Optional, Protocol


class KeySource(Protocol):
    """Minimal interface for any key source."""

    def next_key(self, nbytes: int) -> bytes:
        """Return exactly nbytes of key material (or raise)."""
        ...


class KeySourceType(str, Enum):
    PRNG = "prng"        # deterministic-ish (secrets) for dev
    OS = "os"            # os.urandom
    FILE = "file"        # read from file (for importing QKD outputs)
    QKD_STUB = "qkd_stub"  # placeholder for future integration


# ---- Backward compatibility layer (Stage146 naming) ----
QKDKeySourceType = KeySourceType


@dataclass(frozen=True)
class KeySourceConfig:
    type: KeySourceType = KeySourceType.OS
    file_path: Optional[str] = None
    seed: Optional[int] = None  # reserved (not used by default)


class PRNGKeySource:
    """
    PRNG-based key source using secrets.token_bytes.
    - Good for development; not deterministic by default (still secure RNG).
    """

    def next_key(self, nbytes: int) -> bytes:
        _validate_nbytes(nbytes)
        return secrets.token_bytes(nbytes)


class OSEntropyKeySource:
    """OS entropy source (os.urandom)."""

    def next_key(self, nbytes: int) -> bytes:
        _validate_nbytes(nbytes)
        return os.urandom(nbytes)


class FileKeySource:
    """
    File-based key source:
    - Reads raw bytes from a file.
    - Useful to "plug in" QKD-generated keys exported to a file.
    - If file is exhausted -> raises RuntimeError.

    File format:
    - raw binary recommended (not hex). If you want hex, you can extend later.
    """

    def __init__(self, file_path: str) -> None:
        if not isinstance(file_path, str) or not file_path.strip():
            raise TypeError("file_path must be non-empty str")
        self.path = Path(file_path).expanduser().resolve()
        if not self.path.exists():
            raise FileNotFoundError(f"Key file not found: {self.path}")
        if not self.path.is_file():
            raise ValueError(f"Key file is not a file: {self.path}")

        self._fp = self.path.open("rb")
        self._pos = 0

    def next_key(self, nbytes: int) -> bytes:
        _validate_nbytes(nbytes)
        data = self._fp.read(nbytes)
        self._pos += len(data)
        if len(data) != nbytes:
            raise RuntimeError(
                f"Key file exhausted: needed {nbytes} bytes, got {len(data)} bytes "
                f"(path={self.path}, pos={self._pos})"
            )
        return data

    def close(self) -> None:
        try:
            self._fp.close()
        except Exception:
            pass


class QKDStubKeySource:
    """
    Placeholder for future real QKD integration.
    - For now, behaves like OS entropy but keeps the type explicit.
    """

    def next_key(self, nbytes: int) -> bytes:
        _validate_nbytes(nbytes)
        return os.urandom(nbytes)


def create_key_source(
    src_type: KeySourceType | str,
    *,
    file_path: Optional[str] = None,
    seed: Optional[int] = None,
) -> KeySource:
    """
    Unified factory.

    src_type:
      - "os", "prng", "file", "qkd_stub"
    """
    if isinstance(src_type, str):
        st = src_type.strip().lower()
        try:
            src_type = KeySourceType(st)
        except ValueError as e:
            raise ValueError(f"Unknown key source type: {src_type!r}") from e

    if src_type == KeySourceType.OS:
        return OSEntropyKeySource()

    if src_type == KeySourceType.PRNG:
        # seed reserved for future deterministic mode; currently unused.
        _ = seed
        return PRNGKeySource()

    if src_type == KeySourceType.FILE:
        if not file_path:
            raise ValueError("file_path is required for KeySourceType.FILE")
        return FileKeySource(file_path)

    if src_type == KeySourceType.QKD_STUB:
        return QKDStubKeySource()

    # exhaustive
    raise ValueError(f"Unsupported key source type: {src_type}")


def create_qkd_source(
    src_type: QKDKeySourceType | str = QKDKeySourceType.OS,
    *,
    file_path: Optional[str] = None,
    seed: Optional[int] = None,
) -> KeySource:
    """
    Backward compatible alias used by Stage146 code.

    - If your current code calls create_qkd_source(...), it will keep working.
    - Internally, it uses create_key_source().
    """
    return create_key_source(src_type, file_path=file_path, seed=seed)


def _validate_nbytes(nbytes: int) -> None:
    if not isinstance(nbytes, int):
        raise TypeError(f"nbytes must be int, got {type(nbytes).__name__}")
    if nbytes <= 0:
        raise ValueError(f"nbytes must be positive, got {nbytes}")
    if nbytes > 1024 * 1024:
        # safety guard: 1MB per request
        raise ValueError(f"nbytes too large: {nbytes}")
